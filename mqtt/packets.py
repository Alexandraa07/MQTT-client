from .utils import encode_integer_into_variable_byte, decode_variable_byte_integer, build_fixed_header, read_fixed_header, read_two_byte_integer, read_four_byte_integer, read_utf8_string, read_binary_data, read_byte, encode_utf8_string, encode_binary_data
from .constants import PUBACK_REASON_CODES, CONNACK_REASON_CODES, DISCONNECT_REASON_CODES, PUBLISH_PROPERTY_IDS, CONNACK_PROPERTY_IDS

def build_connect(client_id, keep_alive = 60, clean_start = True, username = "", password = "", properties = b''):

    if not isinstance(client_id, str):
        raise TypeError("Client ID trebuie sa fie string!")

    if not isinstance(keep_alive, int):
        raise TypeError("Keep Alive trebuie sa fie int!")

    if not 0 <= keep_alive <= 65535:
        raise ValueError("Keep Alive trebuie sa fie intre 0 si 65535!")

    if not isinstance(clean_start, bool):
        raise TypeError("Clean Start trebuie sa fie bool!")

    if not isinstance(username, str):
        raise TypeError("Username trebuie sa fie string!")

    if not isinstance(password, str):
        raise TypeError("Password trebuie sa fie string!")

    if password and not username:
        raise ValueError("Password nu poate fi trimisa fara Username!")
    #username, password
    if username and password:
        connect_flags= b"\xc2"
    elif username:
        connect_flags= b"\x82"
    elif password:
        connect_flags= b"\x42"
    else:
        connect_flags= b"\x02"

    #Daca clean_start este False, trebuie să setam bitul 1 din Connect Flags la 0
    if not clean_start:
        connect_flags = bytes([connect_flags[0] & 0xFD])
    
    protocol_name = b"\x00\x04MQTT"
    protocol_version = b"\x05"
    keep_alive_bytes = int(keep_alive).to_bytes(2, "big")
    properties_length = encode_integer_into_variable_byte(len(properties))
    
    variable_header = (protocol_name + protocol_version + connect_flags + keep_alive_bytes + properties_length + properties)    
            
    payload = encode_utf8_string(client_id)
    
    if username:
        username_bytes = encode_utf8_string(username)
        payload = payload + username_bytes
    
    if password:
       pass_bytes = password.encode("utf-8")
       payload = payload + encode_binary_data(pass_bytes)          
    
    remaining_length = len(variable_header) + len(payload)

    fixed_header = build_fixed_header(1, 0, remaining_length)
    
    return fixed_header + variable_header + payload



def parse_connack(data , clean_start = True):

    if len(data) == 0:
        raise ValueError("Pachet gol!")
        
    packet_type, flags, remaining_length, bytes_used = read_fixed_header(data)
    if packet_type != 2:
        raise ValueError("Eroare! Trebuie sa fie pachet de tip 2!")

    if flags != 0:
        raise ValueError("CONNACK Fixed Header Flags invalide!")

    header_length = 1 + bytes_used

    if len(data) != header_length + remaining_length:
        raise ValueError("Remaining Length incorect!")  

    body = data[header_length:]

    if len(body) < 3:
        raise ValueError("CONNACK incomplet!")
    
    connect_acknowledge_flags = body[0]

    if connect_acknowledge_flags & 0xFE != 0x00000000:
        raise ValueError("Eroare!")

    session_present = connect_acknowledge_flags & 0x01
    connect_reason_code = body[1]

    if connect_reason_code not in CONNACK_REASON_CODES:
        raise ValueError("Connect Reason Code invalid!")

    if connect_reason_code != 0 and session_present:
        raise ValueError("Session Present trebuie sa fie 0 cand conexiunea esueaza!")

    if clean_start and connect_reason_code == 0 and session_present:
        raise ValueError("Session Present trebuie sa fie 0 cand Clean Start este 1!")

    properties_length, bytes_used = decode_variable_byte_integer(body[2:])

    position = 2 + bytes_used

    if position + properties_length != len(body):
        raise ValueError("CONNACK Properties Length incorect!")

    properties_data = body[position:position + properties_length]
    properties = parse_connack_properties(properties_data)
    return { "session_present": session_present,
        "reason_code": connect_reason_code,
        "reason_name": CONNACK_REASON_CODES[connect_reason_code],
        "properties": properties
    }


def parse_connack_properties(data):

    properties = {}
    position = 0

    allowed_properties = set(CONNACK_PROPERTY_IDS.values())

    while position < len(data):

        property_id, bytes_used = decode_variable_byte_integer(data[position:])
        position = position + bytes_used

        if property_id not in allowed_properties:
            raise ValueError(f"Proprietatea {hex(property_id)} nu este permisa in CONNACK!")

        if property_id != CONNACK_PROPERTY_IDS["USER_PROPERTY"] and property_id in properties:
            raise ValueError("Proprietate duplicata!")

        if property_id == CONNACK_PROPERTY_IDS["SESSION_EXPIRY_INTERVAL"]:
            value, position = read_four_byte_integer(data, position)

        elif property_id == CONNACK_PROPERTY_IDS["ASSIGNED_CLIENT_IDENTIFIER"]:
            value, position = read_utf8_string(data, position)

        elif property_id == CONNACK_PROPERTY_IDS["SERVER_KEEP_ALIVE"]:
            value, position = read_two_byte_integer(data, position)

        elif property_id == CONNACK_PROPERTY_IDS["AUTHENTICATION_METHOD"]:
            value, position = read_utf8_string(data, position)

        elif property_id == CONNACK_PROPERTY_IDS["AUTHENTICATION_DATA"]:
            value, position = read_binary_data(data, position)

        elif property_id in (CONNACK_PROPERTY_IDS["RESPONSE_INFORMATION"],CONNACK_PROPERTY_IDS["SERVER_REFERENCE"],CONNACK_PROPERTY_IDS["REASON_STRING"]):
            value, position = read_utf8_string(data, position)

        elif property_id == CONNACK_PROPERTY_IDS["RECEIVE_MAXIMUM"]:
            value, position = read_two_byte_integer(data, position)

            if value == 0:
                raise ValueError("Receive Maximum nu poate fi 0!")

        elif property_id == CONNACK_PROPERTY_IDS["TOPIC_ALIAS_MAXIMUM"]:
            value, position = read_two_byte_integer(data, position)

        elif property_id in (CONNACK_PROPERTY_IDS["MAXIMUM_QOS"],CONNACK_PROPERTY_IDS["RETAIN_AVAILABLE"],CONNACK_PROPERTY_IDS["WILDCARD_SUBSCRIPTION_AVAILABLE"],CONNACK_PROPERTY_IDS["SUBSCRIPTION_IDENTIFIER_AVAILABLE"],CONNACK_PROPERTY_IDS["SHARED_SUBSCRIPTION_AVAILABLE"]):
            value, position = read_byte(data, position)

            if property_id == CONNACK_PROPERTY_IDS["MAXIMUM_QOS"] and value not in (0, 1):
                raise ValueError("Maximum QoS trebuie sa fie 0 sau 1!")

        elif property_id == CONNACK_PROPERTY_IDS["MAXIMUM_PACKET_SIZE"]:
            value, position = read_four_byte_integer(data, position)

            if value == 0:
                raise ValueError("Maximum Packet Size nu poate fi 0!")

        properties[property_id] = value

    if (CONNACK_PROPERTY_IDS["AUTHENTICATION_DATA"] in properties and CONNACK_PROPERTY_IDS["AUTHENTICATION_METHOD"] not in properties):
        raise ValueError("Authentication Data necesita Authentication Method!")

    return properties


def build_disconnect(reason_code=0x00, properties=b""):

    if not isinstance(reason_code, int) or isinstance(reason_code, bool):
        raise TypeError("Reason Code trebuie sa fie int!")

    if reason_code not in DISCONNECT_REASON_CODES:
        raise ValueError("Disconnect Reason Code invalid pentru client!")

    if not isinstance(properties, bytes):
        raise TypeError("Properties trebuie sa fie de tip bytes!")

    if reason_code == 0x00 and len(properties) == 0:
        return b"\xE0\x00"

    properties_length = encode_integer_into_variable_byte(len(properties))

    variable_header = (bytes([reason_code]) + properties_length + properties)

    remaining_length = len(variable_header)

    fixed_header = build_fixed_header(14, 0, remaining_length)

    return fixed_header + variable_header


def build_publish(topic_name, payload, QoS_level=0, packet_identifier=None, retain=False):
    if not isinstance(topic_name, str):
        raise TypeError("Topicul trebuie sa fie string!")

    if topic_name =="":
        raise ValueError("Topicul nu poate fi gol!")

    if "+" in topic_name or "#" in topic_name:
        raise ValueError("Topicul nu poate contine wildcard-uri!")

    if isinstance(payload, str):
        payload = payload.encode("utf-8")
        payload_format_indicator = 0x01
    elif isinstance(payload, bytes):
        payload_format_indicator = 0x00
    else:
        raise TypeError("Payload trebuie sa fie string sau bytes!")
    
    if not isinstance(retain, bool):
        raise TypeError("Retain trebuie sa fie bool!")

    if not isinstance(QoS_level, int):
        raise TypeError("Qos Level trebuie sa fie de tip int!")

    if QoS_level not in (0, 1):
        raise ValueError("Qos Level trebuie sa fie 0 sau 1!")

    if QoS_level == 0 and packet_identifier is not None:
        raise ValueError("Packet Indetifier-ul nu trebuie saa existe la Qos 0!")

    if QoS_level == 1:
        if not isinstance(packet_identifier, int):
            raise ValueError("Packet Identifier-ul trebuie sa existe la Qos 1!")

        if packet_identifier < 1 or packet_identifier > 65535:
            raise ValueError("Packet Identifier-ul trebuie sa fie intre 1 si 65535!")
        
    if QoS_level == 0:
        #daca QoS este 0
        if retain is True:
            flags = 0b0001
        else:
            flags = 0b0000
    elif QoS_level == 1:
        #daca QoS este 1
        if retain is True:
            flags = 0b0011
        else:
            flags = 0b0010

    packet_identifier_bytes = b""

    if QoS_level == 1:
        packet_identifier_bytes = packet_identifier.to_bytes(2, "big")


    topic_bytes = encode_utf8_string(topic_name)

    properties = build_publish_properties(payload_format_indicator=payload_format_indicator)

    properties_length = encode_integer_into_variable_byte(len(properties))

    variable_header = topic_bytes + packet_identifier_bytes + properties_length + properties

    remaining_length = len(variable_header) + len(payload)

    fixed_header = build_fixed_header(3,flags, remaining_length)

    return fixed_header + variable_header + payload




def build_publish_properties(payload_format_indicator=None,message_expiry_interval=120,content_type=None,response_topic=None,correlation_data=None,topic_alias=None,user_properties=None,server_topic_alias_maximum=0):
    properties = b""

    #Payload Format Indicator
    if payload_format_indicator is not None:
        if not isinstance(payload_format_indicator, int):
            raise TypeError("Payload Format Indicator trebuie sa fie int!")

        if payload_format_indicator not in (0x00, 0x01):
            raise ValueError("Payload Format Indicator invalid!")

        properties = properties + bytes([PUBLISH_PROPERTY_IDS["PAYLOAD_FORMAT_INDICATOR"]])
        properties = properties + payload_format_indicator.to_bytes(1, "big")

    #Message Expiry Interval
    if message_expiry_interval is not None:
        if not isinstance(message_expiry_interval, int):
            raise TypeError("Message Expiry Interval trebuie sa fie int!")
        
        properties = properties + bytes([PUBLISH_PROPERTY_IDS["MESSAGE_EXPIRY_INTERVAL"]])
        properties = properties + message_expiry_interval.to_bytes(4, "big")

    #Content Type
    if content_type is not None:
        if not isinstance(content_type, str):
            raise TypeError("Content Type trebuie sa fie string!")

        properties = properties + bytes([PUBLISH_PROPERTY_IDS["CONTENT_TYPE"]])
        properties = properties + encode_utf8_string(content_type)

    #Response Topic
    if response_topic is not None:
        if not isinstance(response_topic, str):
            raise TypeError("Response Topic trebuie sa fie string!")

        if not response_topic or "+" in response_topic or "#" in response_topic:
            raise ValueError("Response Topic invalid!")

        properties = properties + bytes([PUBLISH_PROPERTY_IDS["RESPONSE_TOPIC"]])
        properties = properties + encode_utf8_string(response_topic)

    #Correlation Data
    if correlation_data is not None:
        if not isinstance(correlation_data, bytes):
            raise TypeError("Correlation Data trebuie sa fie bytes!")

        properties = properties + bytes([PUBLISH_PROPERTY_IDS["CORRELATION_DATA"]])
        properties = properties + encode_binary_data(correlation_data)

    #Topic Alias
    if topic_alias is not None:
        if not isinstance(topic_alias, int):
            raise TypeError("Topic Alias trebuie sa fie int!")
        
        if not isinstance(server_topic_alias_maximum, int):
            raise TypeError("Server Topic Alias Maxmum trebuie sa fie int!")

        if topic_alias > server_topic_alias_maximum:
            raise ValueError("Topic Alias depaseste limita serverului!")

        properties = properties + bytes([PUBLISH_PROPERTY_IDS["TOPIC_ALIAS"]])
        properties = properties + topic_alias.to_bytes(2, "big")

    #User Property
    if user_properties is not None:
        for name, value in user_properties:
            if not isinstance(name, str) or not isinstance(value, str):
                raise TypeError("Numele si valoarea User Property trebuie sa fie string!")

            properties = properties + bytes([PUBLISH_PROPERTY_IDS["USER_PROPERTY"]])
            properties = properties + encode_utf8_string(name)
            properties = properties + encode_utf8_string(value)

    return properties

def parse_puback(data):
    
    if len(data) == 0:
        raise ValueError("Pachet gol!")
            
    packet_type, flags, remaining_length, bytes_used = read_fixed_header(data)
    if packet_type != 4:
        raise ValueError("Eroare! Trebuie sa fie pachet de tip 4!")
    
    if flags != 0:
        raise ValueError("PUBACK Fixed Header Flags invalide!")
    
    header_length = 1 + bytes_used
    
    if len(data) != header_length + remaining_length:
        raise ValueError("PUBACK Remaining Length incorect!")  
    
    body = data[header_length:]
    
    if remaining_length < 2:
        raise ValueError("PUBACK incomplet!")

    packet_identifier, position = read_two_byte_integer(body, 0)

    if packet_identifier < 1 or packet_identifier > 65535:
        raise ValueError("Packet Identifier-ul trebuie sa fie intre 1 si 65535!")
        
    if remaining_length == 2:
        reason_code = 0x00
        properties = {}

    else:
        reason_code = body[position]
        position = position + 1

        if reason_code not in PUBACK_REASON_CODES:
            raise ValueError("PUBACK Reason Code invalid!")

        if remaining_length == 3:
            properties = {}
        else:
            properties_length, bytes_used = decode_variable_byte_integer(body[position:])
            position = position + bytes_used

            properties_data = body[position:position + properties_length]
            properties = parse_puback_properties(properties_data)
    return { "packet_identifier": packet_identifier,
        "reason_code": reason_code,
        "reason_name": PUBACK_REASON_CODES[reason_code],
        "properties": properties
    }

def parse_puback_properties(data):
    properties = {}
    position = 0

    REASON_STRING = 0x1F
    USER_PROPERTY = 0x26

    while position < len(data):

        property_name, bytes_used = decode_variable_byte_integer(data[position:])
        position = position + bytes_used

        #REASON STRING
        if property_name not in (REASON_STRING, USER_PROPERTY):
            raise ValueError("Propritatea nu este potrivita pentru PUBACK!")

        #USER PROPERTY
        if property_name == REASON_STRING:
            if property_name in properties:
                raise ValueError("Nu poate fi duplicat!")

            value, position = read_utf8_string(data, position)
            properties[property_name] = value

        elif property_name == USER_PROPERTY:

            name, position = read_utf8_string(data, position)
            value, position = read_utf8_string(data, position)
            properties.setdefault(USER_PROPERTY, []).append((name, value))

    return properties

def parse_publish(data):

    if len(data) == 0:
        raise ValueError("Pachet gol!")

    #Citim Fixed Header
    packet_type, flags, remaining_length, bytes_used = read_fixed_header(data)

    if packet_type != 3:
        raise ValueError("Pachetul primit nu este PUBLISH!")

    # Extragem informațiile din Fixed Header
    duplicate = (flags >> 3) & 0x01
    qos = (flags >> 1) & 0x03
    retain = flags & 0x01

    if qos == 3:
        raise ValueError("QoS invalid!")

    if qos == 0 and duplicate == 1:
        raise ValueError("DUP invalid pentru QoS 0!")

    #Verificăm lungimea pachetului
    header_length = 1 + bytes_used

    if len(data) != header_length + remaining_length:
        raise ValueError("Remaining Length incorect!")

    body = data[header_length:]
    position = 0

    #Citim Topic Name
    topic, position = read_utf8_string(body, position)

    if topic == "":
        raise ValueError("Topic Name nu poate fi gol!")

    #Citim Packet Identifier dacă QoS este 1 sau 2
    packet_identifier = None

    if qos > 0:
        packet_identifier, position = read_two_byte_integer(body, position)

        if packet_identifier == 0:
            raise ValueError("Packet Identifier nu poate fi 0!")

    #Citim Properties Length
    properties_length, bytes_used = decode_variable_byte_integer(body[position:])
    position += bytes_used

    if position + properties_length > len(body):
        raise ValueError("Properties Length incorect!")

    properties_data = body[position:position + properties_length]
    position += properties_length

    #Interpretăm proprietățile
    properties = {}
    property_position = 0

    while property_position < len(properties_data):

        property_id, bytes_used = decode_variable_byte_integer(
            properties_data[property_position:]
        )
        property_position += bytes_used

        if property_id != PUBLISH_PROPERTY_IDS["PAYLOAD_FORMAT_INDICATOR"]:
            raise ValueError("Proprietate PUBLISH nesuportată!")

        if property_id in properties:
            raise ValueError("Payload Format Indicator duplicat!")

        value, property_position = read_byte(
            properties_data, property_position
        )

        if value not in (0x00, 0x01):
            raise ValueError("Payload Format Indicator invalid!")

        properties[property_id] = value

    #Ce a rămas reprezintă Payload-ul (mesajul)
    payload = body[position:]

    return {
        "topic": topic,
        "payload": payload,
        "qos": qos,
        "retain": retain,
        "duplicate": duplicate,
        "packet_identifier": packet_identifier,
        "properties": properties
    }





