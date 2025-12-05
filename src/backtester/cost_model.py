class CostModel:
    def __init__(self, slippage_bps=5, commission_rate=0.0):
        self.slippage_bps = slippage_bps
        self.commission_rate = commission_rate

    def calculate_cost(self, price, quantity):
        value = price * abs(quantity)
        slippage = value * (self.slippage_bps / 10000.0)
        commission = value * self.commission_rate
        return slippage + commission
