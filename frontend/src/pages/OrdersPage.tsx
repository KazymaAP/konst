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
      <div className="orders-header">
        <h1>📦 Мои заказы</h1>
        <p>История всех ваших заказов и статусы доставки</p>
      </div>

      {orders.length === 0 ? (
        <div className="empty-orders">
          <div className="empty-icon">📭</div>
          <p className="empty-text">У вас пока нет заказов</p>
          <p className="empty-hint">Создайте первый заказ в каталоге</p>
        </div>
      ) : (
        <div className="order-list">
          {orders.map(order => (
            <div key={order.id} className="order-card">
              <div className="order-card-header">
                <div className="order-id">Заказ #{order.id}</div>
                <span className={`status-badge status-${order.status}`}>
                  {order.status === 'completed' ? '✅ Готов' :
                   order.status === 'pending' ? '⏳ Ожидание' :
                   order.status === 'processing' ? '⚙️ Обработка' : order.status}
                </span>
              </div>
              
              <div className="order-details">
                <div className="order-item-detail">
                  <span className="detail-label">🏢 Бизнес:</span>
                  <strong className="detail-value">{order.business_name}</strong>
                </div>
                <div className="order-item-detail">
                  <span className="detail-label">💰 Цена:</span>
                  <strong className="detail-value">{order.final_price.toLocaleString()} ₽</strong>
                </div>
                <div className="order-item-detail">
                  <span className="detail-label">📅 Дата:</span>
                  <span className="detail-value">{new Date(order.created_at).toLocaleDateString('ru-RU', { 
                    year: 'numeric', 
                    month: 'long', 
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                  })}</span>
                </div>
              </div>

              {order.zip_file_url && (
                <a href={order.zip_file_url} className="download-btn">
                  ⬇️ Скачать бота
                </a>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
