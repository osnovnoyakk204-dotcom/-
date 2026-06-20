# GAMEVERSE Bot

Welcome to the GAMEVERSE Bot project! This bot serves as a two-sided marketplace for buying and selling gaming items and cheats, featuring a complete verification system and secure transactions.

## Features

- User authentication and profile management
- Item listing and management
- Payment processing and transaction management
- Admin functionalities for moderating items and users
- Inline keyboards for easy navigation

## Project Structure

```
gameverse-bot
├── src
│   ├── bot.py                # Main entry point for the Telegram bot
│   ├── config.py             # Configuration settings
│   ├── handlers               # Contains all command handlers
│   ├── keyboards              # Inline keyboards for user interaction
│   ├── middlewares            # Middleware for authentication and throttling
│   ├── models                 # Data models for items, transactions, and users
│   ├── services               # Services for database and Redis interactions
│   └── utils                  # Utility functions
├── alembic                    # Database migration scripts
├── alembic.ini                # Alembic configuration file
├── requirements.txt           # Project dependencies
├── .env.example               # Example environment variables
├── .gitignore                 # Git ignore file
└── README.md                  # Project documentation
```

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/gameverse-bot.git
   cd gameverse-bot
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Set up your environment variables by copying `.env.example` to `.env` and filling in the necessary values.

4. Run the bot:
   ```
   python src/bot.py
   ```

## Usage

- Start the bot by sending the `/start` command.
- Follow the prompts to register, list items, and manage transactions.

## Contributing

Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for details.