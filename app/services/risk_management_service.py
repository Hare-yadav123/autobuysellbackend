from fastapi import HTTPException
from decimal import Decimal
import logging
logger = logging.getLogger(__name__)

# cheack ==========================================
class RiskManagementService:

    def __init__(self) -> None:
        
        # ==========================================
        # RISK SETTINGS
        # ==========================================

        self.risk_settings = {
            "auto_trading_enabled": True,
            "max_positions": 20,
            "max_daily_loss": 5000,
            "order_size": 100,
            "max_position_size": 1000,
        }

    

    async def check_margin(
        self,
        available_margin,
        required_margin,
    ) -> None:
        available = Decimal(str(available_margin))
        required = Decimal(str(required_margin))

        logger.info(
            "Margin check | available=%s | required=%s",
            available,
            required,
        )

        if available < 0 or required < 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid margin values.",
            )

        if required > available:
            raise HTTPException(
                status_code=400,
                detail="Insufficient margin to place the order.",
            )


    # check position ================================
    async def check_position_limit(
        self,
        current_positions: int,
        max_positions: int = 20,
    ) -> None:
        """
        Validate the maximum number of open positions.
        """

        postion_count = len(current_positions)

        if postion_count >= max_positions:
            raise HTTPException(
                status_code=400,
                detail="Maximum position limit reached."
            )

    # check position size ===========================
    async def check_position_size(
        self,
        order_size: float,
        max_position_size: float,
    ) -> None:

        if order_size > max_position_size:
            raise HTTPException(
                status_code=400,
                detail="Order size exceeds maximum position size."
            )

    # check auto trading ============================
    async def check_auto_trading(
        self,
        auto_trading_enabled: bool,
    ) -> None:

        if not auto_trading_enabled:
            raise HTTPException(
                status_code=400,
                detail="Auto trading is disabled."
            )

        
    # cheack daily loss============================
    async def check_daily_loss(
        self,
        daily_loss: float,
        max_daily_loss: float,
    ) -> None:
        """
        Stop trading if daily loss limit is exceeded.
        """

        if daily_loss >= max_daily_loss:
            raise HTTPException(
                status_code=400,
                detail="Daily loss limit exceeded."
            )

    #=============================================
    # get risk settings
    #=============================================
    async def get_risk_settings(self):

        return self.risk_settings

    # ==========================================
    # UPDATE RISK SETTINGS
    # ==========================================

    async def update_risk_settings(
        self,
        auto_trading_enabled: bool,
        max_positions: int,
        max_daily_loss: float,
        order_size: float,
        max_position_size: float,
    ):

        # ==========================================
        # BASIC VALIDATION
        # ==========================================

        if max_positions <= 0:

            raise HTTPException(
                status_code=400,
                detail="Maximum positions must be greater than 0."
            )

        if max_daily_loss <= 0:

            raise HTTPException(
                status_code=400,
                detail="Maximum daily loss must be greater than 0."
            )

        if order_size <= 0:

            raise HTTPException(
                status_code=400,
                detail="Order size must be greater than 0."
            )

        if max_position_size <= 0:

            raise HTTPException(
                status_code=400,
                detail="Maximum position size must be greater than 0."
            )

        if order_size > max_position_size:

            raise HTTPException(
                status_code=400,
                detail="Order size cannot exceed maximum position size."
            )

        # ==========================================
        # UPDATE SETTINGS
        # ==========================================

        self.risk_settings = {

            "auto_trading_enabled":
                auto_trading_enabled,

            "max_positions":
                max_positions,

            "max_daily_loss":
                max_daily_loss,

            "order_size":
                order_size,

            "max_position_size":
                max_position_size,
        }

        return self.risk_settings

    # validate risk======================================
    async def validate_risk(
        self,
        available_margin: float,
        required_margin: float,
        current_positions: int,
        daily_loss: float,
        
        # max_positions: int = 20,
        # max_daily_loss: float = 5000,
        # order_size: float = 100,
        # max_position_size: float = 1000,
        # auto_trading_enabled: bool = True,
    ) -> None:
        """
        Execute all risk validations before placing an order.
        """
       # Get latest risk settings
        settings = self.risk_settings

        await self.check_auto_trading(
            settings["auto_trading_enabled"]
        )

        self.check_margin(
            available_margin,
            required_margin,
        )

        await self.check_position_limit(
            current_positions,
            settings["max_positions"],
        )

        await self.check_position_size(
            settings["order_size"],
            settings["max_position_size"],
        )

        await self.check_daily_loss(
            daily_loss,
            settings["max_daily_loss"],
        )


        
    async def get_dashboard_status(self,user_id: int,):
        
        """
        Return risk summary for dashboard.
        """

        # TODO:
        # Get these values from database
        available_margin = 150000
        required_margin = 35000

        current_positions = 3
        max_positions = 20

        daily_loss = 1200
        max_daily_loss = 5000

        margin_usage = (
            (required_margin / available_margin) * 100
            if available_margin > 0
            else 0
        )

        remaining_positions = (
            max_positions - current_positions
        )

        remaining_loss = (
            max_daily_loss - daily_loss
        )

        if daily_loss >= max_daily_loss:
            risk_level = "HIGH"

        elif daily_loss >= (max_daily_loss * 0.7):
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        return {

            "available_margin": available_margin,

            "required_margin": required_margin,

            "margin_usage": round(margin_usage, 2),

            "daily_loss": daily_loss,

            "max_daily_loss": max_daily_loss,

            "remaining_loss": remaining_loss,

            "current_positions": current_positions,

            "max_positions": max_positions,

            "remaining_positions": remaining_positions,

            "risk_level": risk_level,
        }