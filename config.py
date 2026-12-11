import os
BASE_DIR=os.path.abspath(os.path.dirname(__file__))
class Config:
    SECRET_KEY ='spas_secret-key-change-later'
    DATABASE=os.path.join(
        BASE_DIR,
        'instance',
        'spas.db'
    )