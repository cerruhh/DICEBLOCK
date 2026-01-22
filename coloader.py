import logging
from tomllib import load
import os
from os import path
from dotenv import load_dotenv, dotenv_values

config_path = "config.toml"
load_dotenv()

def check_for_config():
    if not path.exists(config_path) or not path.exists(".env"):
        logging.error("not all config files were found!")
        exit(1)

def load_config() -> dict:
    with open(file=config_path, mode="rb") as file:
        return load(file)

def get_discord_token():
    token = os.getenv("DISCORD_TOKEN")
    if token:
        return token
    else:
        logging.error("The token was not provided")
        exit(1)

def get_discord_guild_id():
    gid = os.getenv("GUILD_ID")
    if gid:
        return gid
    else:
        logging.error("The guild id was not provided")
        exit(1)