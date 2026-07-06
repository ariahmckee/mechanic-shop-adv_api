
class DevelopmentConfig:
    # SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:<YOUR MYSQL PASSWORD>@localhost/<YOUR DATABASE>'
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:d0ntShar3My1nf0@localhost/mechanic_db'
    DEBUG = True

DevelopementConfig = DevelopmentConfig
    
class TestingConfig:
    pass

class ProductionConfig:
    pass
