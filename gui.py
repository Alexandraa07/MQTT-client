import tkinter as tk
import datetime
from tkinter import scrolledtext
from mqtt.connection import MQTTConnection

class GUI:
    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Aplication for CPU parameters usage")

        self.root.geometry("650x600")
        self.root.configure(bg="#121212")

        #apelam functiile care creeaza gui 
        self.create_connection_frame()

        self.create_hardware_frame()

        self.create_logs_frame()

        self.root.mainloop()

    #prima parte, conexiunea MQTT cu broker, login
    def create_connection_frame(self):
        connection_frame= tk.LabelFrame(self.root, text= "MQTT Broker connection", bg= "#1e1e2e", fg= "#00ff88", font= ("Arial", 10, "bold"), padx=10, pady=10)
        connection_frame.pack(fill="x", padx=15, pady=10)

        #pr broker id
        lb_ip= tk.Label(connection_frame, text="Broker IP: ", bg= "#1e1e2e", fg="white")
        lb_ip.grid(row=0, column=0, sticky="w", padx=5, pady=5)
       
        self.entry_ip= tk.Entry(connection_frame, bg="#121212", fg="white", insertbackground="white")
        #punem o valoare de test
        self.entry_ip.insert(0, "broker.hivemq.com")
        self.entry_ip.grid(row=0, column=1, padx=5, pady=5)

        #pt port
        lb_port= tk.Label(connection_frame, text= "Port: ", bg="#1e1e2e", fg= "white")
        lb_port.grid(row=0, column=2, sticky="w", padx=5, pady=5)

        self.entry_port= tk.Entry(connection_frame, width=8, bg="#121212", fg="white", insertbackground="white")
        #punem o valoare de test
        self.entry_port.insert(0, "1883")
        self.entry_port.grid(row=0, column=3, padx=5, pady=5)

        #pt username
        lb_username= tk.Label(connection_frame, text="Username: ", bg="#1e1e2e", fg="white") 
        lb_username.grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entry_username= tk.Entry(connection_frame, bg="#121212", fg="white",insertbackground="white")
        self.entry_username.grid(row=1, column=1, padx=5, pady=5)

        #pt parola
        lb_password= tk.Label(connection_frame, text="Password: ", bg="#1e1e2e", fg="white")
        lb_password.grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.entry_password= tk.Entry(connection_frame, show="*", width=12, bg="#121212", fg="white", insertbackground="white")
        self.entry_password.grid(row=1, column=3, padx=5, pady=5)

        #client id, keepalive
        lb_client_id=tk.Label(connection_frame, text="Client ID:", bg="#1e1e2e", fg="white")
        lb_client_id.grid(row=2, column=0, sticky="w", padx=5, pady=5)
        
        self.entry_client = tk.Entry(connection_frame, bg="#121212", fg="white", insertbackground="white")
        self.entry_client.insert(0, "py_client_gui")
        self.entry_client.grid(row=2, column=1, padx=5, pady=5)

        lb_keep = tk.Label(connection_frame, text="Keep Alive:", bg="#1e1e2e", fg="white")
        lb_keep.grid(row=2, column=2, sticky="w", padx=5, pady=5)
        
        self.entry_keep = tk.Entry(connection_frame, width=8, bg="#121212", fg="white", insertbackground="white")
        self.entry_keep.insert(0, "60")
        self.entry_keep.grid(row=2, column=3, padx=5, pady=5)

        #fsm stare, butoane connect/disconnect
        self.lb_status = tk.Label(connection_frame, text="DECONECTAT", bg="#1e1e2e", fg="#ff5555", font=("Arial", 9, "bold"))
        self.lb_status.grid(row=3, column=0, columnspan=2, sticky="w", padx=5, pady=10)

        btn_connect = tk.Button(connection_frame, text="Connect", bg="#00aa66", fg="white", font=("Arial", 9, "bold"), command=self.on_connect_click)
        btn_connect.grid(row=3, column=2, padx=5, pady=10)

        btn_disconnect = tk.Button(connection_frame, text="Disconnect", bg="#aa2222", fg="white", font=("Arial", 9, "bold"), command=self.on_disconnect_click)
        btn_disconnect.grid(row=3, column=3, padx=5, pady=10)


    def create_hardware_frame(self):
        hardware_frame = tk.LabelFrame(self.root, text="Hardware Monitor & Publish ", bg="#1e1e2e", fg="#00ff88",font=("Arial", 10, "bold"), padx=10, pady=10)
        hardware_frame.pack(fill="x", padx=15, pady=10)

        lb_topic = tk.Label(hardware_frame, text="MQTT Topic:", bg="#1e1e2e", fg="white")
        lb_topic.grid(row=0, column=0, sticky="w", padx=5, pady=5)

        lb_message = tk.Label(hardware_frame, text="Message:", bg="#1e1e2e", fg="white")
        lb_message.grid(row=1, column=0, sticky="w", padx=5, pady=5)

        self.entry_message = tk.Entry(hardware_frame, width=32, bg="#121212", fg="white", insertbackground="white")
        self.entry_message.insert(0, "Salut MQTT!")
        self.entry_message.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5)


        self.entry_topic = tk.Entry(hardware_frame, width=32, bg="#121212", fg="white", insertbackground="white")
        self.entry_topic.insert(0, "cpu/monitor")
        self.entry_topic.grid(row=0, column=1, columnspan=3, sticky="w", padx=5, pady=5)

        #procent CPU
        lb_cpu_title = tk.Label(hardware_frame, text="CPU Usage:", bg="#1e1e2e", fg="white")
        lb_cpu_title.grid(row=2, column=0, sticky="w", padx=5, pady=5)

        #actualizam procentul de CPU
        self.lb_cpu_val = tk.Label(hardware_frame, text="-- %", bg="#1e1e2e", fg="#00d2ff", font=("Arial", 10, "bold"))
        self.lb_cpu_val.grid(row=2, column=1, sticky="w", padx=5, pady=5)

        #RAM
        lb_ram_title = tk.Label(hardware_frame, text="RAM Usage:", bg="#1e1e2e", fg="white")
        lb_ram_title.grid(row=2, column=2, sticky="w", padx=5, pady=5)

        #actualizam procentul de RAM
        self.lb_ram_val = tk.Label(hardware_frame, text="-- %", bg="#1e1e2e", fg="#00d2ff", font=("Arial", 10, "bold"))
        self.lb_ram_val.grid(row=2, column=3, sticky="w", padx=5, pady=5)

        btn_publish = tk.Button(hardware_frame, text="Send", bg="#3b4252", fg="white", font=("Arial", 9, "bold"), command=self.on_publish_click)
        btn_publish.grid(row=3, column=0, columnspan=4, padx=5, pady=10)

        btn_subscribe = tk.Button(hardware_frame, text="Subscribe", bg="#4f46e5", fg="white", font=("Arial", 9, "bold"), command=self.on_subscribe_click)
        btn_subscribe.grid(row=3, column=2, columnspan=2, padx=5, pady=10)

        btn_unsubscribe = tk.Button(hardware_frame, text="Unsubscribe", bg="#860655", fg="white", font=("Arial", 9, "bold"), command=self.on_unsubscribe_click)
        btn_unsubscribe.grid(row=3, column=4, columnspan=2, padx=5, pady=10)

    def create_logs_frame(self):
        logs_frame = tk.LabelFrame(self.root, text="Logs", bg="#1e1e2e", fg="#00ff88", font=("Arial", 10, "bold"), padx=10, pady=10)
        logs_frame.pack(fill="both", expand = True, padx=15, pady=10)

        self.log_area= scrolledtext.ScrolledText(logs_frame, bg="#121212", fg="#00ff88", insertbackground="white", font=("Consolas", 10))
        self.log_area.pack(fill="both", expand=True)
        
        #mesaj initial test
        self.log("[SYSTEM] Ready to connect")

    def log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)



    #functionalitatea butonului connect
    def on_connect_click(self):
        #citim datele din entry-uri
        ip = self.entry_ip.get()
        port = self.entry_port.get()
        client_id = self.entry_client.get()
        keep_alive = self.entry_keep.get()

        #citim username si passw
        username= self.entry_username.get()
        password= self.entry_password.get()

        self.log(f"[SYSTEM] Se incearca conectarea la {ip}:{port}...")

        #ob de conexiune MQTT
        self.mqtt_conn = MQTTConnection(host=ip, port=port, client_id=client_id, keep_alive=keep_alive, logger=self.log, username=username, password= password)
        
        #apelam functia de conectare TCP
        self.mqtt_conn.connect_tcp()
        success = self.mqtt_conn.connect_mqtt()

        if success:
            self.lb_status.config(text="CONECTAT", fg="#00ff88")
        else:
            self.lb_status.config(text="EROARE CONEXIUNE", fg="#ff5555")

    #functionalitatea butonului send
    def on_publish_click(self):

        topic = self.entry_topic.get()
        message = self.entry_message.get()

        if not self.mqtt_conn.mqtt_connected:
            self.log("[ERROR] Nu exista conexiune la broker!")
            return

        self.mqtt_conn.publish(topic, message)

    #functionalitatea butonului disconnect
    def on_disconnect_click(self):

        if not hasattr(self, "mqtt_conn") or self.mqtt_conn.client is None:
            self.log("[SYSTEM] Nu exista o conexiune activa!")
            return

        self.mqtt_conn.disconnect()
        self.lb_status.config(text="DECONECTAT", fg="#ff5555")

    #functionalitate buton subscribe
    def on_subscribe_click(self):
        topic= self.entry_topic.get()

        if not hasattr(self, "mqtt_conn") or not self.mqtt_conn.mqtt_connected:
            self.log("[ERROR] Nu exista conexiune la broker")
            return 
        self.mqtt_conn.subscribe(topic, qos=0)

    #functionalitate buton unsubscribe
    def on_unsubscribe_click(self):
        topic = self.entry_topic.get()

        if not hasattr(self, "mqtt_conn") or not self.mqtt_conn.mqtt_connected:
            self.log("[ERROR] Nu exista conexiune la broker!")
            return
        self.mqtt_conn.unsubscribe(topic)