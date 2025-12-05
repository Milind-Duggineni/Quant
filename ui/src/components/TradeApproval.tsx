import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface Order {
    id: string;
    symbol: string;
    side: string;
    qty: number;
    order_type: string;
    stop_loss?: number;
    take_profit?: number;
    expectancy?: number;
}

const TradeApproval: React.FC = () => {
    const [orders, setOrders] = useState<Order[]>([]);
    const [loading, setLoading] = useState<string | null>(null);

    const fetchOrders = async () => {
        try {
            const res = await axios.get('http://localhost:8000/trading/pending');
            setOrders(res.data);
        } catch (e) {
            console.error("Failed to fetch orders", e);
        }
    };

    useEffect(() => {
        const interval = setInterval(fetchOrders, 2000);
        return () => clearInterval(interval);
    }, []);

    const handleApprove = async (orderId: string) => {
        setLoading(orderId);
        try {
            await axios.post(`http://localhost:8000/trading/approve/${orderId}`);
            await fetchOrders();
        } catch (e: any) {
            if (e.response && e.response.status === 400) {
                alert("Order expired or invalid. Refreshing list...");
                await fetchOrders(); // Clear stale order
            } else {
                alert("Failed to approve order. Check console for details.");
                console.error(e);
            }
        } finally {
            setLoading(null);
        }
    };

    const handleReject = async (orderId: string) => {
        setLoading(orderId);
        try {
            await axios.post(`http://localhost:8000/trading/reject/${orderId}`);
            await fetchOrders();
        } catch (e) {
            alert("Failed to reject order.");
        } finally {
            setLoading(null);
        }
    };

    if (orders.length === 0) {
        return (
            <div className="bg-white/50 backdrop-blur-sm rounded-xl border border-gray-200/50 p-6 text-center mb-8">
                <p className="text-gray-500 text-sm font-medium">System Idle. No pending orders.</p>
            </div>
        );
    }

    return (
        <div className="mb-8">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-bold text-gray-800 flex items-center">
                    <span className="w-3 h-3 bg-amber-500 rounded-full mr-2 animate-pulse"></span>
                    Action Required
                    <span className="ml-2 bg-amber-100 text-amber-800 text-xs font-semibold px-2.5 py-0.5 rounded-full">
                        {orders.length} Pending
                    </span>
                </h2>
            </div>

            <div className="grid gap-4 grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
                {orders.map((order) => (
                    <div key={order.id} className="bg-white rounded-xl shadow-lg border-l-4 border-blue-500 overflow-hidden transition-transform hover:scale-[1.02]">
                        <div className="p-5">
                            <div className="flex justify-between items-start mb-4">
                                <div>
                                    <h3 className="text-2xl font-bold text-gray-900">{order.symbol}</h3>
                                    <span className={`inline-block px-2 py-1 rounded text-xs font-bold uppercase tracking-wide ${order.side === 'BUY' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                                        }`}>
                                        {order.side}
                                    </span>
                                </div>
                                <div className="text-right">
                                    <p className="text-sm text-gray-500">Quantity</p>
                                    <p className="text-lg font-mono font-semibold">{order.qty}</p>
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4 mb-6 text-sm">
                                <div className="bg-gray-50 p-2 rounded">
                                    <span className="block text-gray-500 text-xs">Stop Loss</span>
                                    <span className="font-mono text-red-600">{order.stop_loss || 'N/A'}</span>
                                </div>
                                <div className="bg-gray-50 p-2 rounded">
                                    <span className="block text-gray-500 text-xs">Take Profit</span>
                                    <span className="font-mono text-green-600">{order.take_profit || 'N/A'}</span>
                                </div>
                            </div>

                            <div className="flex space-x-3">
                                <button
                                    onClick={() => handleReject(order.id)}
                                    disabled={loading === order.id}
                                    className="flex-1 px-4 py-2 bg-gray-100 text-gray-700 font-semibold rounded-lg hover:bg-gray-200 transition-colors disabled:opacity-50"
                                >
                                    Reject
                                </button>
                                <button
                                    onClick={() => handleApprove(order.id)}
                                    disabled={loading === order.id}
                                    className="flex-1 px-4 py-2 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 shadow-md transition-all disabled:opacity-50 flex justify-center items-center"
                                >
                                    {loading === order.id ? (
                                        <svg className="animate-spin h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                        </svg>
                                    ) : (
                                        'Approve'
                                    )}
                                </button>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default TradeApproval;
