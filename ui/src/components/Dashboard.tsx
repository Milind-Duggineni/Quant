import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import TradeApproval from './TradeApproval';

interface BacktestResult {
    total_return: number;
    sharpe_ratio: number;
    max_drawdown: number;
    equity_curve: { date: string; equity: number }[];
}

const Dashboard: React.FC = () => {
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<BacktestResult | null>(null);
    const [orchState, setOrchState] = useState<string>("IDLE");

    const fetchStatus = async () => {
        try {
            const res = await axios.get('http://localhost:8000/orchestrator/status');
            setOrchState(res.data.state);
        } catch (e) {
            console.error(e);
        }
    };

    useEffect(() => {
        const interval = setInterval(fetchStatus, 1000);
        return () => clearInterval(interval);
    }, []);

    const runProgram = async () => {
        try {
            await axios.post('http://localhost:8000/orchestrator/run');
        } catch (e) {
            alert("Failed to start program");
        }
    };

    const runBacktest = async () => {
        setLoading(true);
        try {
            const response = await axios.post('http://localhost:8000/backtest/run', {
                initial_capital: 100000,
                start_date: "2023-01-01",
                end_date: "2023-12-31",
                strategy_params: { short_window: 20, long_window: 50 }
            });
            setResult(response.data);
        } catch (error) {
            console.error("Backtest failed", error);
            alert("Backtest failed. Ensure backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const getStatusColor = (state: string) => {
        switch (state) {
            case 'IDLE': return 'bg-gray-100 text-gray-600';
            case 'SCANNING': return 'bg-blue-100 text-blue-600 animate-pulse';
            case 'ANALYZING': return 'bg-purple-100 text-purple-600 animate-pulse';
            case 'RANKING': return 'bg-indigo-100 text-indigo-600';
            case 'WAITING_FOR_APPROVAL': return 'bg-amber-100 text-amber-600 font-bold';
            case 'EXECUTING': return 'bg-green-100 text-green-600';
            default: return 'bg-gray-100 text-gray-600';
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 font-['Inter'] text-gray-900">
            {/* Navbar */}
            <nav className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between h-16">
                        <div className="flex items-center">
                            <div className="flex-shrink-0 flex items-center">
                                <span className="text-2xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-indigo-600">
                                    QuantDev
                                </span>
                                <span className="ml-2 text-xs font-medium text-gray-500 px-2 py-0.5 rounded bg-gray-100">PRO</span>
                            </div>
                        </div>
                        <div className="flex items-center space-x-4">
                            <div className={`px-3 py-1 rounded-full text-xs font-semibold tracking-wide uppercase ${getStatusColor(orchState)}`}>
                                {orchState.replace(/_/g, ' ')}
                            </div>
                            <button
                                onClick={runProgram}
                                disabled={orchState !== 'IDLE'}
                                className={`flex items-center px-4 py-2 rounded-lg text-sm font-bold shadow-sm transition-all ${orchState === 'IDLE'
                                    ? 'bg-blue-600 text-white hover:bg-blue-700 hover:shadow-md'
                                    : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                                    }`}
                            >
                                {orchState === 'IDLE' ? (
                                    <>
                                        <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                                        Run Program
                                    </>
                                ) : 'System Active...'}
                            </button>
                        </div>
                    </div>
                </div>
            </nav>

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                {/* Trade Approval Section */}
                <TradeApproval />

                {/* Backtest Section */}
                <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                    <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                        <h2 className="text-lg font-bold text-gray-800">Strategy Performance</h2>
                        <button
                            onClick={runBacktest}
                            disabled={loading}
                            className="text-sm text-blue-600 hover:text-blue-800 font-medium"
                        >
                            {loading ? 'Simulating...' : 'Run New Backtest'}
                        </button>
                    </div>

                    <div className="p-6">
                        {result ? (
                            <div className="space-y-6">
                                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                                    <div className="bg-gray-50 p-4 rounded-lg">
                                        <p className="text-sm text-gray-500">Total Return</p>
                                        <p className={`text-2xl font-bold ${result.total_return >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                                            {(result.total_return * 100).toFixed(2)}%
                                        </p>
                                    </div>
                                    <div className="bg-gray-50 p-4 rounded-lg">
                                        <p className="text-sm text-gray-500">Sharpe Ratio</p>
                                        <p className="text-2xl font-bold text-gray-900">{result.sharpe_ratio.toFixed(2)}</p>
                                    </div>
                                    <div className="bg-gray-50 p-4 rounded-lg">
                                        <p className="text-sm text-gray-500">Max Drawdown</p>
                                        <p className="text-2xl font-bold text-red-600">{(result.max_drawdown * 100).toFixed(2)}%</p>
                                    </div>
                                </div>

                                <div className="h-96 w-full">
                                    <ResponsiveContainer width="100%" height="100%">
                                        <LineChart data={result.equity_curve}>
                                            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                                            <XAxis
                                                dataKey="date"
                                                tick={{ fontSize: 12 }}
                                                tickFormatter={(str) => new Date(str).toLocaleDateString()}
                                            />
                                            <YAxis domain={['auto', 'auto']} tick={{ fontSize: 12 }} />
                                            <Tooltip
                                                contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)' }}
                                            />
                                            <Legend />
                                            <Line
                                                type="monotone"
                                                dataKey="equity"
                                                stroke="#2563eb"
                                                strokeWidth={2}
                                                dot={false}
                                                activeDot={{ r: 6 }}
                                            />
                                        </LineChart>
                                    </ResponsiveContainer>
                                </div>
                            </div>
                        ) : (
                            <div className="text-center py-20 text-gray-400">
                                <svg className="w-16 h-16 mx-auto mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1} d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
                                </svg>
                                <p>No backtest data available. Run a simulation to see results.</p>
                            </div>
                        )}
                    </div>
                </div>
            </main>
        </div>
    );
};

export default Dashboard;
