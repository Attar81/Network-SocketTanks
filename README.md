# Network Tank Game

## Description
This is a multiplayer tank game built with Python and Pygame that uses socket programming for network communication. Players control tanks in a 2D environment, can move around the map, and shoot at other players. The game follows a client-server architecture where multiple clients can connect to a central server to play together.

## Features
- Multiplayer gameplay with support for up to 4 players
- Real-time tank movement and shooting mechanics
- Client-server architecture using sockets
- Simple 2D graphics using Pygame

## Project Structure
- `src/client.py`: Contains the client-side game logic, including tank and bullet classes
- `src/server.py`: Implements the game server that handles player connections and game state
- `src/config.py`: Configuration file with network settings and game parameters

## Requirements
- Python 3.x
- Pygame 2.5.0

## Installation
1. Clone the repository:
```bash
git clone https://github.com/yourusername/network_proj.git
cd network_proj
```

2. Create and activate a virtual environment (optional but recommended):
```bash
python -m venv env
.\env\Scripts\activate
```

3. Install the required packages:
```bash
pip install -r requirements.txt
```

## How to Run
1. Start the server:
```bash
python src/server.py
```

2. Start the client(s) in separate terminal windows:
```bash
python src/client.py
```

3. By default, the game connects to localhost (127.0.0.1). To play over a network, modify the IP address in `config.py`.

## Game Controls
- WASD: Move the tank
- Mouse: Aim
- Left Click: Shoot

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.