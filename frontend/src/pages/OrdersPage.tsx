import { useState, useEffect } from 'react'
import { getApiUrl } from '../utils/api'

interface Order {
  id: number
  status: string
  business_name: string
  final_price: number
  created_at: string
  zip_file_url?: string
}

interface User {
  id: number
  token: string
}

interface Props {
  user: User
}

export default function OrdersPage({ user }: Props) {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')

  useEffect(() => {
    const fetchOrders = async () => {
      try {
        const apiUrl = getApiUrl()
        const response = await fetch(`${apiUrl}/api/orders/my`, {
          headers: { 'Authorization': `Bearer ${user.token}` }
        })
        
        if (response.ok) {
          const data = await response.json()
          setOrders(data.orders)
        } else {
          setError('Ошибка загрузки заказов')
        }
      } catch (err) {
        console.error('Ошибка загрузки заказов:', err)
        setError('Ошибка подключения к серверу')
      } finally {
        setLoading(false)
      }
    }

    fetchOrders()
  }, [user.token])

  if (loading) return <div className="loading">Загрузка заказов...</div>

  if (error) return <div className="error-message">{error}</div>

  return (
    <div className="orders-page">
      <h1>Мои заказы</h1>

      {orders.length === 0 ? (
        <div className="empty-cart">
          <p>У вас пока нет заказов</p>
        </div>
      ) : (
        <div className="order-list">
          {orders.map(order => (
            <div key={order.id} className="order-card">
              <div className="order-header">
                <div className="order-id">Заказ #{order.id}</div>
                <span className={`status-badge status-${order.status}`}>
                  {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                </span>
              </div>
              
              <div className="order-items">
                <div className="order-item-detail">
                  <span>Бизнес:</span>
                  <strong>{order.business_name}</strong>
                </div>
                <div className="order-item-detail">
                  <span>Цена:</span>
                  <strong>{order.final_price.toLocaleString()} ₽</strong>
                </div>
                <div className="order-item-detail">
                  <span>Дата:</span>
                  <span>{new Date(order.created_at).toLocaleDateString('ru-RU')}</span>
                </div>
              </div>

              {order.zip_file_url && (
                <div style={{ marginTop: '15px' }}>
                  <a href={order.zip_file_url} className="proceed-btn" style={{ display: 'inline-block', textDecoration: 'none', width: 'auto', padding: '10px 20px' }}>
                    📥 Скачать бота
                  </a>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
