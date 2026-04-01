from pydantic import BaseModel

# Used for approving investments
class InvestmentApproveRequest(BaseModel):
    investment_id: int
    reason: str

# Used for rejecting investments
class InvestmentRejectRequest(BaseModel):
    reason: str

# Used for suspending investments
class InvestmentSuspendRequest(BaseModel):
    reason: str

# Used for overriding investments
class InvestmentOverrideRequest(BaseModel):
    amount: float = None
    plan: str = None
    duration: int = None
