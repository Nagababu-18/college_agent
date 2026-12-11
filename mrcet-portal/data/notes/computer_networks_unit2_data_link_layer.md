# Computer Networks - Unit 2: Data Link Layer (sample notes)

## Functions
Framing, error control, flow control and medium access control (MAC).

## Error detection
- Parity check: adds one bit so the number of 1s is even/odd.
- CRC (cyclic redundancy check): sender divides data by a generator polynomial and appends the remainder; receiver divides again, a non-zero remainder means an error.
- Checksum: sum of data words, complemented.

## Flow control
- Stop-and-wait: send one frame, wait for ACK. Simple but slow.
- Sliding window: Go-Back-N resends all frames after a lost one; Selective Repeat resends only the lost frame.

## MAC protocols
- ALOHA (pure 18.4% max efficiency, slotted 36.8%).
- CSMA/CD (Ethernet): listen before sending, stop on collision, back off.
- CSMA/CA (Wi-Fi): avoid collisions using RTS/CTS.
