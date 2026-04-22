import { useState, useEffect } from 'react'
import { getApiUrl } from '../utils/api'

interface Order {
  id: number
  user_id: number
  status: string
  final_price: number
  created_at: string
}

interface Analytics {
  total_orders: number
  paid_orders: number
  total_revenue: number
  total_users: number
  conversion_rate: number
  top_modules: any[]
}

interface User {
  id: number
  token: string
}

interface Props {
  user: User
}

// Mock данные для демо-режима
const DEMO_ORDERS: Order[] = [
  { id: 1, user_id: 101, status: 'completed', final_price: 5999, created_at: '2025-01-15' },
  { id: 2, user_id: 102, status: 'paid', final_price: 3499, created_at: '2025-01-14' },
  { id: 3, user_id: 103, status: 'building', final_price: 7999, created_at: '2025-01-13' },
  { id: 4, user_id: 104, status: 'pending', final_price: 2999, created_at: '2025-01-12' },
  { id: 5, user_id: 105, status: 'completed', final_price: 9999, created_at: '2025-01-11' },
]

const DEMO_ANALYTICS: Analytics = {
  total_orders: 245,
  paid_orders: 198,
  total_revenue: 1245000,
  total_users: 340,
  conversion_rate: 81,
  top_modules: [
    { name: 'Payment Module', times_ordered: 128 },
    { name: 'Analytics Module', times_ordered: 95 },
    { name: 'AI Assistant', times_ordered: 78 },
  ],
}

export default function AdminPanel({ user }: Props) {
  const [orders, setOrders] = useState<Order[]>([])
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    const fetchData = async () => {
      try {
        const apiUrl = getApiUrl()
        let ordersData = DEMO_ORDERS
        let analyticsData = DEMO_ANALYTICS

        try {
          const ordersRes = await fetch(`${apiUrl}/api/admin/orders`, {
            headers: { 'Authorization': `Bearer ${user.token}` }
          })
          if (ordersRes.ok) {
            const data = await ordersRes.json()
            ordersData = data.orders
          }
        } catch (err) {
          console.warn('Using demo orders')
        }

        try {
          const analyticsRes = await fetch(`${apiUrl}/api/admin/analytics`, {
            headers: { 'Authorization': `Bearer ${user.token}` }
          })
          if (analyticsRes.ok) {
            const data = await analyticsRes.json()
            analyticsData = data.analytics
          }
        } catch (err) {
          console.warn('Using demo analytics')
        }

        setOrders(ordersData)
        setAnalytics(analyticsData)
      } catch (err) {
        console.error('Ошибка:', err)
        setError('Ошибка подключения к серверу')
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [user.token])

  const updateOrderStatus = async (orderId: number, newStatus: string) => {
    try {
      const apiUrl = getApiUrl()
      const response = await fetch(`${apiUrl}/api/admin/order/${orderId}/status`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify({ status: newStatus })
      })

      if (response.ok) {
        setOrders(orders.map(o =>
          o.id === orderId ? { ...o, status: newStatus } : o
        ))
      } else {
        setError('Ошибка обновления статуса')
      }
    } catch (err) {
      console.error('Ошибка обновления:', err)
      setOrders(orders.map(o =>
        o.id === orderId ? { ...o, status: newStatus } : o
      ))
    }
  }

  if (loading) return <div className="admin-loading">Загрузка...</div>

  return (
    <div className="admin-dashboard">
      {/* ЛЕВАЯ КОЛОНКА - НАВИГАЦИЯ */}
      <div className="admin-sidebar">
        <div className="sidebar-header">
          <div className="logo-icon">⚙️</div>
          <h2>Admin</h2>
        </div>

        <nav className="sidebar-nav">
          <button
            className={`nav-item ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
          >
            <span className="nav-icon">📊</span>
            <span>Overview</span>
          </button>
          <button
            className={`nav-item ${activeTab === 'orders' ? 'active' : ''}`}
            onClick={() => setActiveTab('orders')}
          >
            <span className="nav-icon">📦</span>
            <span>Orders</span>
          </button>
          <button
            className={`nav-item ${activeTab === 'analytics' ? 'active' : ''}`}
            onClick={() => setActiveTab('analytics')}
          >
            <span className="nav-icon">📈</span>
            <span>Analytics</span>
          </button>
          <button
            className={`nav-item ${activeTab === 'users' ? 'active' : ''}`}
            onClick={() => setActiveTab('users')}
          >
            <span className="nav-icon">👥</span>
            <span>Users</span>
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="user-badge">
            <div className="avatar">👤</div>
            <div className="user-info">
              <p className="user-name">Admin</p>
              <p className="user-status">Online</p>
            </div>
          </div>
        </div>
      </div>

      {/* ЦЕНТРАЛЬНАЯ И ПРАВАЯ КОЛОНКИ */}
      <div className="admin-main">
        <div className="admin-header">
          <h1>Dashboard</h1>
          <div className="header-actions">
            <button className="action-btn">🔔</button>
            <button className="action-btn">⚙️</button>
          </div>
        </div>

        {error && <div className="admin-error">{error}</div>}

        {activeTab === 'overview' && analytics && (
          <div className="admin-content">
            {/* МЕТРИКИ */}
            <div className="metrics-grid">
              <div className="metric-card metric-primary">
                <div className="metric-header">
                  <h3>Total Orders</h3>
                  <span className="metric-icon">📋</span>
                </div>
                <div className="metric-value">{analytics.total_orders}</div>
                <div className="metric-trend">
                  <span className="trend-up">↑ 12%</span> vs last month
                </div>
              </div>

              <div className="metric-card metric-secondary">
                <div className="metric-header">
                  <h3>Paid Orders</h3>
                  <span className="metric-icon">✅</span>
                </div>
                <div className="metric-value">{analytics.paid_orders}</div>
                <div className="metric-trend">
                  <span className="trend-up">↑ 8%</span> vs last month
                </div>
              </div>

              <div className="metric-card metric-accent">
                <div className="metric-header">
                  <h3>Total Revenue</h3>
                  <span className="metric-icon">💰</span>
                </div>
                <div className="metric-value">{(analytics.total_revenue / 1000).toFixed(0)}K ₽</div>
                <div className="metric-trend">
                  <span className="trend-up">↑ 24%</span> vs last month
                </div>
              </div>

              <div className="metric-card metric-gradient">
                <div className="metric-header">
                  <h3>Conversion Rate</h3>
                  <span className="metric-icon">🎯</span>
                </div>
                <div className="metric-value">{analytics.conversion_rate}%</div>
                <div className="metric-trend">
                  <span className="trend-up">↑ 3%</span> vs last month
                </div>
              </div>
            </div>

            {/* ГРАФИКИ И ТАБЛИЦЫ */}
            <div className="charts-section">
              <div className="chart-container">
                <div className="chart-header">
                  <h3>Sales Projections</h3>
                  <select className="period-select">
                    <option>Last 7 days</option>
                    <option>Last 30 days</option>
                    <option>Last quarter</option>
                  </select>
                </div>
                <div className="chart-placeholder">
                  <svg viewBox="0 0 400 200" className="line-chart">
                    <defs>
                      <linearGradient id="grad1" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" style={{ stopColor: '#a855f7', stopOpacity: 0.3 }} />
                        <stop offset="100%" style={{ stopColor: '#a855f7', stopOpacity: 0 }} />
                      </linearGradient>
                      <linearGradient id="grad2" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" style={{ stopColor: '#ec4899', stopOpacity: 0.3 }} />
                        <stop offset="100%" style={{ stopColor: '#ec4899', stopOpacity: 0 }} />
                      </linearGradient>
                    </defs>
                    {/* Grid */}
                    <g stroke="#333" strokeWidth="0.5" opacity="0.3">
                      <line x1="0" y1="50" x2="400" y2="50" />
                      <line x1="0" y1="100" x2="400" y2="100" />
                      <line x1="0" y1="150" x2="400" y2="150" />
                    </g>
                    {/* Line 1 - Purple */}
                    <polyline points="0,150 50,120 100,100 150,80 200,90 250,70 300,60 350,50 400,45" stroke="#a855f7" strokeWidth="3" fill="none" />
                    {/* Line 2 - Pink */}
                    <polyline points="0,170 50,140 100,120 150,110 200,115 250,100 300,90 350,75 400,65" stroke="#ec4899" strokeWidth="3" fill="none" />
                    {/* Line 3 - Cyan */}
                    <polyline points="0,180 50,160 100,140 150,125 200,130 250,120 300,110 350,95 400,85" stroke="#06b6d4" strokeWidth="2.5" fill="none" strokeDasharray="5,5" />
                    {/* Axis */}
                    <line x1="0" y1="190" x2="400" y2="190" stroke="#666" strokeWidth="1" />
                    <line x1="0" y1="0" x2="0" y2="190" stroke="#666" strokeWidth="1" />
                  </svg>
                  <div className="chart-legend">
                    <span className="legend-item" style={{ borderColor: '#a855f7' }}>Orders</span>
                    <span className="legend-item" style={{ borderColor: '#ec4899' }}>Revenue</span>
                    <span className="legend-item" style={{ borderColor: '#06b6d4' }}>Users</span>
                  </div>
                </div>
              </div>

              <div className="chart-container">
                <div className="chart-header">
                  <h3>Distribution</h3>
                </div>
                <div className="chart-placeholder pie-chart">
                  <svg viewBox="0 0 200 200" className="pie">
                    <circle cx="100" cy="100" r="80" fill="none" stroke="#a855f7" strokeWidth="30" strokeDasharray="150.8 251.2" strokeDashoffset="0" />
                    <circle cx="100" cy="100" r="80" fill="none" stroke="#ec4899" strokeWidth="30" strokeDasharray="100.5 251.2" strokeDashoffset="-150.8" />
                    <circle cx="100" cy="100" r="80" fill="none" stroke="#06b6d4" strokeWidth="30" strokeDasharray="50 251.2" strokeDashoffset="-251.3" />
                  </svg>
                  <div className="pie-legend">
                    <div className="pie-item">
                      <span className="pie-dot" style={{ backgroundColor: '#a855f7' }}></span>
                      <span>60%</span>
                    </div>
                    <div className="pie-item">
                      <span className="pie-dot" style={{ backgroundColor: '#ec4899' }}></span>
                      <span>25%</span>
                    </div>
                    <div className="pie-item">
                      <span className="pie-dot" style={{ backgroundColor: '#06b6d4' }}></span>
                      <span>15%</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* ТАБЛИЦА ЛУЧШИХ МОДУЛЕЙ */}
            <div className="table-container">
              <div className="table-header">
                <h3>Top Modules</h3>
                <button className="view-all-btn">View all →</button>
              </div>
              <table className="detailed-table">
                <thead>
                  <tr>
                    <th>Module</th>
                    <th>Orders</th>
                    <th>Revenue</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {analytics.top_modules.map((mod, idx) => (
                    <tr key={idx} className={`status-${idx === 0 ? 'success' : idx === 1 ? 'pending' : 'info'}`}>
                      <td className="module-name">{mod.name}</td>
                      <td className="module-orders">{mod.times_ordered}</td>
                      <td className="module-revenue">{(mod.times_ordered * 2500).toLocaleString()} ₽</td>
                      <td className="module-status">
                        <span className={`status-badge status-${idx === 0 ? 'success' : 'pending'}`}>
                          {idx === 0 ? '✓ Active' : '⏳ Building'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'orders' && (
          <div className="admin-content">
            <div className="table-container">
              <div className="table-header">
                <h3>Orders</h3>
                <div className="table-actions">
                  <input type="text" placeholder="Search orders..." className="search-input" />
                  <button className="filter-btn">⚙️ Filter</button>
                </div>
              </div>
              <table className="orders-detailed-table">
                <thead>
                  <tr>
                    <th>Order ID</th>
                    <th>User</th>
                    <th>Amount</th>
                    <th>Status</th>
                    <th>Date</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map(order => (
                    <tr key={order.id} className={`status-${order.status}`}>
                      <td className="order-id">#{order.id.toString().padStart(4, '0')}</td>
                      <td className="user-cell">User #{order.user_id}</td>
                      <td className="amount-cell">{order.final_price.toLocaleString()} ₽</td>
                      <td className="status-cell">
                        <span className={`status-badge status-${order.status}`}>
                          {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                        </span>
                      </td>
                      <td className="date-cell">{order.created_at}</td>
                      <td className="action-cell">
                        <select
                          value={order.status}
                          onChange={(e) => updateOrderStatus(order.id, e.target.value)}
                          className="status-select"
                        >
                          <option value="pending">Pending</option>
                          <option value="paid">Paid</option>
                          <option value="building">Building</option>
                          <option value="completed">Completed</option>
                          <option value="failed">Failed</option>
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'analytics' && analytics && (
          <div className="admin-content">
            <div className="analytics-grid">
              <div className="analytics-card">
                <h3>Revenue Growth</h3>
                <div className="mini-chart">
                  <p className="mini-value">{(analytics.total_revenue / 1000).toFixed(0)}K ₽</p>
                  <p className="mini-trend">📈 +24% from last month</p>
                </div>
              </div>
              <div className="analytics-card">
                <h3>Active Users</h3>
                <div className="mini-chart">
                  <p className="mini-value">{analytics.total_users}</p>
                  <p className="mini-trend">👥 +32 new users</p>
                </div>
              </div>
              <div className="analytics-card">
                <h3>Avg Order Value</h3>
                <div className="mini-chart">
                  <p className="mini-value">{Math.round(analytics.total_revenue / analytics.total_orders).toLocaleString()} ₽</p>
                  <p className="mini-trend">💰 -5% from last week</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'users' && (
          <div className="admin-content">
            <div className="table-container">
              <div className="table-header">
                <h3>Users</h3>
                <button className="export-btn">⬇️ Export</button>
              </div>
              <table className="users-table">
                <thead>
                  <tr>
                    <th>User ID</th>
                    <th>Total Orders</th>
                    <th>Total Spent</th>
                    <th>Join Date</th>
                  </tr>
                </thead>
                <tbody>
                  {Array.from({ length: 5 }).map((_, idx) => (
                    <tr key={idx}>
                      <td className="user-id">User #{101 + idx}</td>
                      <td className="orders-count">{5 + idx}</td>
                      <td className="spent-amount">{((5 + idx) * 1500).toLocaleString()} ₽</td>
                      <td className="join-date">2024-{12 - idx}-{15 - idx}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
