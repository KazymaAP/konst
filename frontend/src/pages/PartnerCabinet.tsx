import { useState, useEffect } from 'react'
import { getApiUrl } from '../utils/api'

interface Partner {
  id: number
  balance: number
  commission: number
  referral_link: string
  referral_code: string
}

interface User {
  id: number
  token: string
}

interface Props {
  user: User
}

export default function PartnerCabinet({ user }: Props) {
  const [partner, setPartner] = useState<Partner | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string>('')
  const [withdrawAmount, setWithdrawAmount] = useState('')

  useEffect(() => {
    const fetchPartner = async () => {
      try {
        const apiUrl = getApiUrl()
        const response = await fetch(`${apiUrl}/api/partner/info`, {
          headers: { 'Authorization': `Bearer ${user.token}` }
        })

        if (response.ok) {
          const data = await response.json()
          setPartner(data.partner)
        } else {
          setError('Вы не партнёр или нет доступа')
        }
      } catch (err) {
        console.error('Ошибка:', err)
        setError('Ошибка загрузки данных партнёра')
      } finally {
        setLoading(false)
      }
    }

    fetchPartner()
  }, [user.token])

  const handleWithdraw = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!partner || parseFloat(withdrawAmount) > partner.balance) {
      alert('Недостаточно средств')
      return
    }

    try {
      const apiUrl = getApiUrl()
      const response = await fetch(`${apiUrl}/api/partner/withdraw`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${user.token}`
        },
        body: JSON.stringify({
          amount: parseFloat(withdrawAmount),
          payment_method: 'telegram_stars'
        })
      })

      if (response.ok) {
        alert('Запрос на выплату отправлен')
        setWithdrawAmount('')
      } else {
        setError('Ошибка при запросе выплаты')
      }
    } catch (err) {
      console.error('Ошибка:', err)
      setError('Ошибка сервера')
    }
  }

  if (loading) return <div className="loading">Загрузка...</div>
  if (error) return <div className="error-message">{error}</div>
  if (!partner) return <div className="error-message">Партнёр не найден</div>

  return (
    <div className="partner-page">
      <h1>Партнёрский кабинет</h1>

      <div className="partner-stats">
        <div className="stat-box">
          <div className="label">Ваш баланс</div>
          <div className="value">{partner.balance.toLocaleString()} ₽</div>
        </div>
        <div className="stat-box">
          <div className="label">Комиссия</div>
          <div className="value">{partner.commission}%</div>
        </div>
      </div>

      <div className="checkout-form" style={{ maxWidth: '600px', marginBottom: '30px' }}>
        <h3 style={{ marginBottom: '20px', color: '#fff' }}>Реферальная ссылка</h3>
        <div style={{ display: 'flex', gap: '12px' }}>
          <input
            type="text"
            value={partner.referral_link}
            readOnly
            className="search-input"
            style={{ flex: 1 }}
          />
          <button
            onClick={() => navigator.clipboard.writeText(partner.referral_link)}
            className="proceed-btn"
            style={{ width: 'auto', padding: '12px 20px' }}
          >
            📋 Копировать
          </button>
        </div>
        <p style={{ marginTop: '12px', color: '#cbd5e1', fontSize: '14px' }}>Код: <strong>{partner.referral_code}</strong></p>
      </div>

      <div className="checkout-form" style={{ maxWidth: '600px' }}>
        <h3 style={{ marginBottom: '20px', color: '#fff' }}>Запросить выплату</h3>
        <form onSubmit={handleWithdraw}>
          <div className="form-group">
            <label>Сумма (₽)</label>
            <input
              type="number"
              value={withdrawAmount}
              onChange={(e) => setWithdrawAmount(e.target.value)}
              max={partner.balance}
              placeholder="Введите сумму"
              required
            />
          </div>
          <button type="submit" className="checkout-button">
            Запросить выплату
          </button>
        </form>
      </div>
    </div>
  )
}
