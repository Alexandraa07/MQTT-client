from .constants import FIXED_FLAGS

# functie care transforma un numar intreg in forma binara numita Variable Byte Integer
# folosit pentru dimensiuni variabile
def encode_integer_into_variable_byte(x):
    encoded_bytes = bytearray()

    if not 0 <= x <= 268435455:
        raise ValueError("Valoare in afara limitelor MQTT!")
    
    while True:
        encoded_byte = x % 128
        x = int(x) // 128
        if x > 0:
            encoded_byte = encoded_byte | 128
        encoded_bytes.append(encoded_byte)
        if x <= 0:
            break
    return bytes(encoded_bytes)

# inversa functiei encode_integer_into_variable_byte()
def decode_variable_byte_integer(data):

    if len(data) == 0:
        raise ValueError("Variable Byte Integer lipsa!")
    
    bytes_used = 0
    multiplier = 1
    value = 0

    for encoded_byte in data:
        bytes_used = bytes_used + 1
        if multiplier > 128 * 128 * 128:
            raise ValueError("Eroare!")
        
        value = value + (encoded_byte & 127) * multiplier

        multiplier = multiplier * 128

        if (encoded_byte & 128) == 0:
            if bytes_used > 1 and value < 128 ** (bytes_used - 1):
                raise ValueError("Variable Byte Integer nu este codificat minimal!")
            break
        elif bytes_used == 4:
            raise ValueError("Eroare! Nu pot fi mai mult de 4 octeti!")

    if bytes_used > 0 and (encoded_byte & 128) != 0:
        raise ValueError("Variable Byte Integer incomplet!")

    return value, bytes_used

#transforma un string într-un UTF-8 Encoded String, conform MQTT.
# Mai intai transformăm lungimea în 2 bytes, folosind ordinea Big Endian. 
# Apoi concatenm lungimea cu textul propriu-zis.

def encode_utf8_string(value):
    if not isinstance(value, str):
        raise TypeError("Valoarea trebuie să fie string!")

    encoded = value.encode("utf-8")

    if len(encoded) > 65535:
        raise ValueError("String-ul este prea mare!")

    return len(encoded).to_bytes(2, "big") + encoded


# functie care asteapta toti octetii de la server inainte de a lucra cu acestia
def recv_bytes(client, number_of_bytes):
    if number_of_bytes < 0:
        raise ValueError("Numarul de octeti nu poate fi negativ!")
    
    result = b''

    while len(result) < number_of_bytes:
        x = client.recv(number_of_bytes - len(result))

        if x == b'':
            raise ConnectionError("Conexiunea a esuat!")
        result = result + x

    return result

# functie pentru construirea FIXED HEADER
def build_fixed_header(packet_type, flags, remaining_length):
    if packet_type < 1 or packet_type > 15:
        raise ValueError("Eroare! Packet_type trebuie sa fie intre 1 si 15!")
    if flags < 0 or flags > 15:
        raise ValueError("Eroare! Flags trebuie sa fie intre 0 si 15!")

    if packet_type in FIXED_FLAGS:
        if flags != FIXED_FLAGS[packet_type]:
            raise ValueError("Eroare! Flag invalid pentru acest pachet!")
    first_byte = (packet_type << 4) | flags
    first_byte = bytes([first_byte])

    second_byte = encode_integer_into_variable_byte(remaining_length)
    fixed_header = first_byte + second_byte

    return fixed_header

def read_fixed_header(data):
    if len(data) < 2:
        raise ValueError("Fixed Header incomplet!")
    
    packet_type = data[0] >> 4
    flags = data[0] & 0b00001111

    if packet_type < 1 or packet_type > 15:
        raise ValueError("Eroare! Packet_type trebuie sa fie intre 1 si 15!")

    if packet_type in FIXED_FLAGS:
        if flags != FIXED_FLAGS[packet_type]:
            raise ValueError("Eroare! Flag invalid pentru acest pachet!")

    remaining_length, bytes_used = decode_variable_byte_integer(data[1:])
    return packet_type, flags, remaining_length, bytes_used

#primește un pachet MQTT complet de la broker
def receive_packet(client):
        first_byte = recv_bytes(client, 1)
        remaining_length_encoded = b''

        x = recv_bytes(client, 1)
        while (x[0] & 128) != 0:
            remaining_length_encoded = remaining_length_encoded + x
            
            if len(remaining_length_encoded) == 4:
                raise ValueError("Remaining Length invalid!")

            x = recv_bytes(client, 1)

        remaining_length_encoded = remaining_length_encoded + x

        fixed_header = first_byte + remaining_length_encoded
        remaining_length, bytes_used = decode_variable_byte_integer(remaining_length_encoded)

        if bytes_used != len(remaining_length_encoded):
            raise ValueError("Remaining Length invalid!")
        
        body = recv_bytes(client, remaining_length)

        return fixed_header + body


#citește un singur byte
def read_byte(data, position):
    if position + 1 > len(data):
        raise ValueError("Date insuficiente pentru Byte!")

    value = data[position]
    return value, position + 1

#citește un număr reprezentat pe 2 byte
def read_two_byte_integer(data, position):
    if position + 2 > len(data):
        raise ValueError("Date insuficiente pentru Two Byte Integer!")

    value = int.from_bytes(data[position:position + 2], "big")
    return value, position + 2

#citește un număr reprezentat pe 4 bytes
def read_four_byte_integer(data, position):
    if position + 4 > len(data):
        raise ValueError("Date insuficiente pentru Four Byte Integer!")

    value = int.from_bytes(data[position:position + 4], "big")
    return value, position + 4

#citește un camp de tip Binary Data dintr-un pachet MQTT
def read_binary_data(data, position):
    length, position = read_two_byte_integer(data, position)

    if position + length > len(data):
        raise ValueError("Binary Data incomplet!")

    value = data[position:position + length]
    return value, position + length

def encode_binary_data(value):
    if not isinstance(value, bytes):
        raise TypeError("Datele trebuie sa fie bytes!")

    if len(value) > 65535:
        raise ValueError("Binary Data depaseste 65535 de octeti!")

    return len(value).to_bytes(2, "big") + value

#citește un string UTF-8 dintr-un pachet MQTT
def read_utf8_string(data, position):
    value, position = read_binary_data(data, position)

    try:
        decoded = value.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("String UTF-8 invalid!")

    return decoded, position

