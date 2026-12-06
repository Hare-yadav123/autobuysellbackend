from app.services.broker.angelone_service import AngelOneBroker
from app.services.broker.zerodha_service import ZerodhaBroker


def get_broker_service(broker_name, access_token):

    if broker_name == "ANGELONE":
        return AngelOneBroker(access_token)

    # if broker_name == "ZERODHA":
    #     return ZerodhaBroker(access_token)

    raise ValueError("Unsupported broker")