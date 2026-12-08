import socket
import threading
import queue
from .utils import receive_packet
from .packets import build_disconnect, build_connect, parse_connack, build_publish
from .subscription import build_subscribe, parse_suback, build_unsubscribe, parse_unsuback
from .packets import parse_puback, build_disconnect, build_connect, parse_connack, build_publish

class MQTTConnection:
    def __init__(self, host, port = 1883, client_id="mqtt_client", keep_alive= 60, logger= None, username= "", password=""):
        self.host = host
        self.port = int(port)
        self.client_id = client_id
        self.keep_alive = int(keep_alive)
        self.logger = logger
        self.client = None
        self.username= username
        self.password= password
        self.mqtt_connected = False
        #self.packet_id=1

        self.next_packet_identifier = 1

        #Thread-ul receptor
        self.receiver_thread = None

        #Starea receptorului
        self.receiver_running = False

        #Mesajele PUBLISH primite
        self.message_queue = queue.Queue()

        #Raspunsurile așteptate
        self.pending_responses = {}

        #Protecția accesului la dicționar
        self.response_lock = threading.Lock()



    def log(self, msg):
        if self.logger:
            self.logger(msg)
        else:
            print(msg)


    def connect_tcp(self):

        try: 
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((self.host, self.port))
            self.log(f"[TCP] Conectat la {self.host}:{self.port}")
            return True

        except OSError as e:
            self.log("Eroare la conectarea TCP: " + str(e))
            return False

    def connect_mqtt(self):

        if self.client is None:
            self.log("Nu exista o conexiune TCP activa!")
            return False

        self.mqtt_connected = False

        try:
            packet = build_connect(client_id=self.client_id, keep_alive=self.keep_alive, username=self.username, password=self.password)
            self.log("Connect trimis (HEX): " + packet.hex(" "))
            self.client.sendall(packet)

            response = receive_packet(self.client)

            self.log("Raspuns broker:"+ response.hex(" "))

            connack = parse_connack(response, clean_start=True)

            if connack["reason_code"] == 0x00:
                self.mqtt_connected = True
                self.log("Conexiunea MQTT a reusit!")
                self.log("Session Present: " + str(connack["session_present"]))
                return True

            
            else:
                self.log("Conexiunea TCP a reusit!")
                return False

        except OSError as e:
            self.log("Eroare la comunicarea cu brokerul: " + str(e))
            return False

        except (ValueError, IndexError) as e:
            self.log("Eroare la construirea sau verificarea pachetului MQTT: " + str(e))
            return False


    def publish(self, topic, payload, QoS_level=1, retain=False, packet_identifier=None):
        if self.client is None or not self.mqtt_connected:
            self.log("Nu exista o conexiune MQTT activa!")
            return False

        if QoS_level == 1 and packet_identifier is None:
            packet_identifier = self.generate_packet_identifier()

        try:
            packet = build_publish(topic, payload, QoS_level = QoS_level, packet_identifier = packet_identifier, retain=retain)

            self.log("PUBLISH trimis (HEX): " + packet.hex(" "))

            self.client.sendall(packet)

            if QoS_level == 0:
                self.log("PLUBLISH QoS 0 trimis!")
                return True

            if QoS_level == 1:
                response = receive_packet(self.client)
                self.log("PUBACK primit (HEX): " + response.hex(" "))

                puback = parse_puback(response)

                if puback["packet_identifier"] != packet_identifier:
                    raise ValueError("Packet Identifier din PUBACK nu corespunde!")
            
                if puback["reason_code"] in (0x00, 0x10):
                    self.log("PUBACK primit: " + puback["reason_name"])
                    self.log("Mesajul a fost confirmat de broker!")
                    return True
                
                self.log("PUBACK: " + puback["reason_name"])
                return False

        except (OSError, ValueError, TypeError) as e:
            self.log("Eroare la publicarea mesajului: " + str(e))
            return False

    
    def disconnect(self, reason_code=0x00, properties=b""):

        if self.client is None:
            self.log("Nu exista o conexiune TCP activa!")
            return False

        if not self.mqtt_connected:
            self.log("Nu exista o conexiune MQTT activa!")
            self.client.close()
            self.client = None
            return False

        try:
            packet = build_disconnect(reason_code, properties)

            self.log("DISCONNECT trimis (HEX): " + packet.hex(" "))

            self.client.sendall(packet)

            self.log("Pachet DISCONNECT trimis cu succes!")
            return True

        except (OSError, ValueError) as e:
            self.log("Eroare la deconectare: " + str(e))
            return False

        finally:
            try:
                self.client.close()
                self.log("Conexiunea TCP a fost inchisa!")
            except OSError as e:
                self.log("Eroare la inchiderea conexiunii: " + str(e))
            finally:
                self.client = None
                self.mqtt_connected = False


    def subscribe(self, topic, qos=0):

        if self.client is None or not self.mqtt_connected:
            self.log("Nu exista o conexiune MQTT activa")
            return False
        try:
            current_id=self.generate_packet_identifier()

            packet= build_subscribe(current_id, topic, qos)
            self.log("SUBSCRIBE trimis (HEX): "+ packet.hex(" "))

            self.client.sendall(packet)

            response= receive_packet(self.client)
            self.log("Raspuns SUBACK (HEX): "+ response.hex(" "))

            suback= parse_suback(response)
            #verif
            if suback["packet_id"] != current_id:
                self.log("Eroare: packet id din SUBACK nu coresp")
                return False
            if suback["reason_code"] in (0x00, 0x01, 0x02):
                self.log(f"Abonat cu succes la '{topic}' ({suback['reason_name']})")
                return True
            else:
                self.log(f"Abonare respinsa")
                return False
        except (OSError, ValueError, TypeError) as e:
            self.log("Eroare la abonare SUBSCRIBE: " + str(e))
            return False

    def unsubscribe(self, topic):
        if self.client is None or not self.mqtt_connected:
            self.log("Nu exista o conexiune MQTT activa")
            return False
        try:
            current_id=self.generate_packet_identifier()

            packet = build_unsubscribe(current_id, topic)
            self.log("UNSUBSCRIBE trimis (HEX): " + packet.hex(" "))

            self.client.sendall(packet)

            response = receive_packet(self.client)
            self.log("Raspuns UNSUBACK (HEX): " + response.hex(" "))

            unsuback = parse_unsuback(response)

            if unsuback["packet_id"] != current_id:
                self.log("Eroare: packet id din UNSUBACK nu coresp")
                return False

            if unsuback["reason_code"] == 0x00:
                self.log(f"Dezabonat cu succes de la '{topic}'!")
                return True
            else:
                self.log(f"Dezabonare esuata")
                return False

        except (OSError, ValueError, TypeError) as e:
           self.log("Eroare la dezabonare (UNSUBSCRIBE): " + str(e))
           return False


    def generate_packet_identifier(self):
        packet_identifier = self.next_packet_identifier


        self.next_packet_identifier += 1

        if self.next_packet_identifier > 65535:
            self.next_packet_identifier = 1

        return packet_identifier
