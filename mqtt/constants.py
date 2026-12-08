FIXED_FLAGS = {
    1: 0,   # CONNECT
    2: 0,   # CONNACK
    4: 0,   # PUBACK
    5: 0,   # PUBREC
    6: 2,   # PUBREL
    7: 0,   # PUBCOMP
    8: 2,   # SUBSCRIBE
    9: 0,   # SUBACK
    10: 2,  # UNSUBSCRIBE
    11: 0,  # UNSUBACK
    12: 0,  # PINGREQ
    13: 0,  # PINGRESP
    14: 0,  # DISCONNECT
}


CONNACK_REASON_CODES = {
    0x00: "Success",
    0x80: "Unspecified error",
    0x81: "Malformed Packet",
    0x82: "Protocol Error",
    0x83: "Implementation specific error",
    0x84: "Unsupported Protocol Version",
    0x85: "Client Identifier not valid",
    0x86: "Bad User Name or Password",
    0x87: "Not authorized",
    0x88: "Server unavailable",
    0x89: "Server busy",
    0x8A: "Banned",
    0x8C: "Bad authentication method",
    0x90: "Topic Name invalid",
    0x95: "Packet too large",
    0x97: "Quota exceeded",
    0x99: "Payload format invalid",
    0x9A: "Retain not supported",
    0x9B: "QoS not supported",
    0x9C: "Use another server",
    0x9D: "Server moved",
    0x9F: "Connection rate exceeded"
}

DISCONNECT_REASON_CODES = {
    0x00,  # Normal disconnection
    0x04,  # Disconnect with Will Message
    0x80,  # Unspecified error
    0x81,  # Malformed Packet
    0x82,  # Protocol Error
    0x83   # Implementation specific error
}

PUBLISH_PROPERTY_IDS = {
    "PAYLOAD_FORMAT_INDICATOR": 0x01,
    "MESSAGE_EXPIRY_INTERVAL": 0x02,
    "CONTENT_TYPE": 0x03,
    "RESPONSE_TOPIC": 0x08,
    "CORRELATION_DATA": 0x09,
    "TOPIC_ALIAS": 0x23,
    "USER_PROPERTY": 0x26
}

CONNACK_PROPERTY_IDS = {
    "SESSION_EXPIRY_INTERVAL": 0x11,
    "ASSIGNED_CLIENT_IDENTIFIER": 0x12,
    "SERVER_KEEP_ALIVE": 0x13,
    "AUTHENTICATION_METHOD": 0x15,
    "AUTHENTICATION_DATA": 0x16,
    "RESPONSE_INFORMATION": 0x1A,
    "SERVER_REFERENCE": 0x1C,
    "REASON_STRING": 0x1F,
    "RECEIVE_MAXIMUM": 0x21,
    "TOPIC_ALIAS_MAXIMUM": 0x22,
    "MAXIMUM_QOS": 0x24,
    "RETAIN_AVAILABLE": 0x25,
    "USER_PROPERTY": 0x26,
    "MAXIMUM_PACKET_SIZE": 0x27,
    "WILDCARD_SUBSCRIPTION_AVAILABLE": 0x28,
    "SUBSCRIPTION_IDENTIFIER_AVAILABLE": 0x29,
    "SHARED_SUBSCRIPTION_AVAILABLE": 0x2A
}


SUBACK_REASON_CODES ={
    0x00: "Granted QoS 0",
    0x01: "Granted QoS 1",
    0x02: "Granted QoS 2",
    0x80: "Unspecified error",
    0x83: "Implementation specific error",
    0x87: "Not authorized",
    0x8F: "Topic Filter invalid",
    0x91: "Packet Identifier in use",
    0x97: "Quota exceeded",
    0x9E: "Shared Subscriptions not supported",
    0xA1: "Subscription Identifiers not supported",
    0xA2: "Wildcard Subscriptions not supported"
}

UNSUBACK_REASON_CODES ={
    0x00: "Success",
    0x11: "No subscription existed",
    0x80: "Unspecified error",
    0x83: "Implementation specific error",
    0x87: "Not authorized",
    0x8F: "Topic Filter invalid",
    0x91: "Packet Identifier in use"
}
PUBACK_REASON_CODES = {
    0x00: "Success",
    0x10: "No matching subscribers",
    0x80: "Unspecified error",
    0x83: "Implementation specific error",
    0x87: "Not authorized",
    0x90: "Topic Name invalid",
    0x91: "Packet Identifier in use",
    0x97: "Quota exceeded",
    0x99: "Payload format invalid"

}