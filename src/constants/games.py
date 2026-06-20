# Supported games and category definitions

# Main supported games (PUBG Mobile removed)
SUPPORTED_GAMES = [
    "Standoff 2",
    "Матрешка РП",
    "Call of Duty Mobile",
    "Читы и ПО",
]

# Matreshka RP categories
MATRESHKA_CATEGORIES = [
    "вирты",
    "аккаунт",
    "услуги",
    "предметы",
    "донат",
]

# Categories per game (used for buyer filters and seller validation)
CATEGORIES = {
    "Матрешка РП": MATRESHKA_CATEGORIES,
    "Standoff 2": [
        "ножи",
        "оружие",
        "перчатки",
        "скины",
        "читы",
    ],
    "Call of Duty Mobile": [
        "снаряжение",
        "оружие",
        "скины",
        "читы",
    ],
    "Читы и ПО": [
        "подписка 7д",
        "подписка 30д",
    ],
}
