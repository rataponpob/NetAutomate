import threading
from queue import Queue
from getpass import getpass
from netmiko import ConnectHandler

# Define username and password to login to all routers with
USER = 'cisco'
PASSWORD = 'cisco'

# Define router IPs
routers = ['192.168.135.140', '192.168.135.141', '192.168.135.142']

def ssh_session(router_ip, output_q):
    output_dict = {}
    device = {
        'device_type': 'cisco_ios', 
        'ip': router_ip, 
        'username': USER, 
        'password': PASSWORD, 
        'verbose': False
    }
    
    try:
        # Use a distinct variable name for the connection instance
        connection = ConnectHandler(**device)
        output = connection.send_command("show version")
        connection.disconnect()
        output_dict[router_ip] = output
    except Exception as e:
        output_dict[router_ip] = f"Failed to connect: {str.e}" if 'str.e' in locals() else f"Failed to connect: {e}"
        
    output_q.put(output_dict)


if __name__ == "__main__":
    output_q = Queue()
    threads = []

    # Start thread for each router in routers list
    for router in routers:
        my_thread = threading.Thread(target=ssh_session, args=(router, output_q))
        threads.append(my_thread)
        my_thread.start()

    # Wait for all threads to complete using .join() directly on the threads list
    for my_thread in threads:
        my_thread.join()

    # Retrieve everything off the queue
    while not output_q.empty():
        my_dict = output_q.get()
        for k, val in my_dict.items():
            print(f"--- Output for {k} ---")
            print(val)
            print("-" * 40)