import heapq
import time

class Order:
    def __init__(self, order_id, side, price, quantity, timestamp=None):
        self.order_id = order_id
        self.side = side # 'buy' or 'sell'
        self.price = price
        self.quantity = quantity
        self.timestamp = timestamp or time.time()

    def __lt__(self, other):
        if self.side == 'buy':
            # Higher price priority for buy
            return self.price > other.price
        else:
            # Lower price priority for sell
            return self.price < other.price

class OrderBookSimulator:
    def __init__(self):
        self.bids = [] # Max heap (negative prices for min heap impl or custom object)
        self.asks = [] # Min heap
        self.order_map = {}
        self.order_counter = 0

    def add_limit_order(self, side, price, quantity):
        self.order_counter += 1
        order = Order(self.order_counter, side, price, quantity)
        
        if side == 'buy':
            heapq.heappush(self.bids, order)
        else:
            heapq.heappush(self.asks, order)
            
        self.order_map[order.order_id] = order
        return order.order_id

    def get_best_bid(self):
        return self.bids[0].price if self.bids else None

    def get_best_ask(self):
        return self.asks[0].price if self.asks else None

    def execute_market_order(self, side, quantity):
        """
        Walk the book to fill a market order.
        Returns (avg_price, filled_qty)
        """
        filled_qty = 0
        total_cost = 0
        
        target_queue = self.asks if side == 'buy' else self.bids
        
        while quantity > 0 and target_queue:
            best_order = target_queue[0]
            
            trade_qty = min(quantity, best_order.quantity)
            trade_price = best_order.price
            
            total_cost += trade_qty * trade_price
            filled_qty += trade_qty
            quantity -= trade_qty
            
            # Update order in book
            best_order.quantity -= trade_qty
            if best_order.quantity <= 0:
                heapq.heappop(target_queue)
                if best_order.order_id in self.order_map:
                    del self.order_map[best_order.order_id]
                    
        avg_price = total_cost / filled_qty if filled_qty > 0 else 0
        return avg_price, filled_qty
