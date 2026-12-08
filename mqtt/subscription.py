from .utils import(
    encode_integer_into_variable_byte,
    build_fixed_header,
    encode_utf8_string,
    read_fixed_header,
    read_two_byte_integer,
    decode_variable_byte_integer
)
from .constants import SUBACK_REASON_CODES
from .constants import UNSUBACK_REASON_CODES
#pachetul subscribe
def build_subscribe(packet_id, topic, qos=0, properties=b""):
    #verificari
    if not isinstance(packet_id, int):
        raise TypeError("packet id trebuie sa fie int")
    if not 1<=packet_id<=65535:
        raise ValueError("packet id intre 1 si 65535")
    if not isinstance(topic, str):
        raise TypeError("tpicul trebuie string")
    if topic=="":
        raise ValueError("topicul nu trebuie sa fie gol")
    if qos not in (0,1,2):
        raise ValueError("qos trebuie sa fie 0 1 sau 2")
    if not isinstance(properties, bytes):
        raise TypeError("Properties trebuie sa fie bytes!")
    
    #variable header
    properties_length = encode_integer_into_variable_byte(len(properties))
    variable_header = packet_id.to_bytes(2, "big") + properties_length + properties

    #payload
    subscription_options= bytes([qos])
    payload= encode_utf8_string(topic) + subscription_options

    #fixed header
    remaining_length= len(variable_header) + len(payload)
    fixed_header = build_fixed_header(8, 2, remaining_length)

    return fixed_header + variable_header + payload

def parse_suback(data):
    if len(data) ==0:
        raise ValueError("pachet suback gol")

    #citim fixed header
    packet_type, flags, remaining_length, bytes_used= read_fixed_header(data)

    if packet_type !=9:
        raise ValueError("pachetul suback de tip 9")
    if flags!=0:
        raise ValueError("flags invalid")

    header_length= 1+ bytes_used
    if len(data) != header_length + remaining_length:
        raise ValueError("suback remaining length incorect")

    body= data[header_length:]
    if len(body)<4:
        raise ValueError("suback incomplet")

    #variable header
    packet_id, position= read_two_byte_integer(body, 0)

    properties_length, properties_bytes= decode_variable_byte_integer(body[position:])
    position= position+properties_bytes

    if position+properties_length >=len(body):
        raise ValueError("suback prop length incorect")
    position=position+properties_length 
    #payload
    reason_code= body[position]
    if reason_code not in SUBACK_REASON_CODES:
        raise ValueError("reason code incorect")

    return {
        "packet_id": packet_id,
        "reason_code": reason_code,
        "reason_name": SUBACK_REASON_CODES[reason_code]
    }

def build_unsubscribe(packet_id, topic, properties=b""):
    if not isinstance(packet_id, int):
        raise TypeError("pachetul id trebuie sa fie int")
    if not 1<=packet_id<=65535:
        raise ValueError("pachet id intre 1 si 65535")
    if not isinstance(topic, str):
        raise TypeError("tpicul trebuie string")
    if topic=="":
        raise ValueError("topicul nu trebuie sa fie gol")
    if not isinstance(properties, bytes):
        raise TypeError("Properties trebuie sa fie bytes!")

    #variable header
    properties_length= encode_integer_into_variable_byte(len(properties))
    variable_header = packet_id.to_bytes(2, "big") + properties_length + properties

    #payload
    payload = encode_utf8_string(topic)

    #fixed header
    remaining_length = len(variable_header) + len(payload)
    fixed_header = build_fixed_header(10, 2, remaining_length)

    return fixed_header + variable_header + payload

def parse_unsuback(data):
    if len(data) == 0:
        raise ValueError("unsuback gol!")

    packet_type, flags, remaining_length, bytes_used = read_fixed_header(data)

    if packet_type != 11:
        raise ValueError("pachetul unsuback de tipul 11")
    if flags != 0:
        raise ValueError("flags invalid")

    header_length = 1 + bytes_used
    if len(data) != header_length + remaining_length:
        raise ValueError("remaining length incorect")

    body = data[header_length:]

    if len(body) < 4:
        raise ValueError("pachet incomplet")

    packet_id, position = read_two_byte_integer(body, 0)

    properties_length, prop_bytes = decode_variable_byte_integer(body[position:])
    position = position + prop_bytes

    if position + properties_length >= len(body):
        raise ValueError("prop length incorect")

    position = position + properties_length

    reason_code = body[position]

    if reason_code not in UNSUBACK_REASON_CODES:
        raise ValueError("UNSUBACK Reason Code invalid!")

    return {
        "packet_id": packet_id,
        "reason_code": reason_code,
        "reason_name": UNSUBACK_REASON_CODES[reason_code]
    }
        

