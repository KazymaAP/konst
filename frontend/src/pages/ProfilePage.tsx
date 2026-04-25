import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getApiUrl } from '../utils/api'

interface User {
  id: number
  first_name: string
  telegram_id: number
  is_admin?: boolean
  is_partner?: boolean
  created_at?: string
  token?: string
}

interface Props {
  user: User
  onLogout?: () => void
}

export default function ProfilePage({ user, onLogout }: Props) {
  const [isEditing, setIsEditing] = useState(false)
  const [editData, setEditData] = useState({
    first_name: user.first_name || ''
  })
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  // Парсить дату регистрации
  const registrationDate = user.created_at 
    ? new Date(user.created_at).toLocaleDateString('ru-RU', { 
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    : 'Неизвестно'

  const handleEditChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setEditData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSaveEdit = async () => {
    setLoading(true)
    setError('')
    setMessage('')

    try {
      // TODO: Когда будет готов эндпоинт на бэкенде для обновления профиля
      // const apiUrl = getApiUrl()
      // const response = await fetch(`${apiUrl}/api/profile/update`, {
      //   method: 'POST',
      //   headers: {
      //     'Content-Type': 'application/json',
      //     'Authorization': `Bearer ${user.token}`
      //   },
      //   body: JSON.stringify(editData)
      // })

      // if (response.ok) {
      //   setMessage('✅ Профиль успешно обновлен')
      //   setIsEditing(false)
      // } else {
      //   setError('Ошибка при обновлении профиля')
      // }
      
      // Временно просто закрываем редактирование
      setMessage('✅ Профиль обновлен (функция в разработке)')
      setIsEditing(false)
    } catch (err) {
      setError('Ошибка: ' + (err as any).message)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    if (window.confirm('Вы уверены? Вы будете разлогинены')) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      localStorage.removeItem('cart')
      if (onLogout) onLogout()
      navigate('/')
    }
  }

  return (
    <div className="profile-page">
      <div className="profile-header-section">
        <h1>👤 Мой профиль</h1>
        <p>Информация вашего аккаунта</p>
      </div>

      <div className="profile-card">
        <div className="profile-header">
          <div className="profile-avatar">👤</div>
          <div className="profile-main-info">
            {isEditing ? (
              <div className="edit-form">
                <input
                  type="text"
                  name="first_name"
                  value={editData.first_name}
                  onChange={handleEditChange}
                  placeholder="Ваше имя"
                  className="edit-input"
                />
              </div>
            ) : (
              <>
                <h2>{user.first_name}</h2>
                <p className="telegram-id">ID: {user.telegram_id}</p>
              </>
            )}
          </div>
        </div>

        <div className="profile-info">
          <div className="info-row">
            <span className="label">📅 Дата регистрации:</span>
            <span className="value">{registrationDate}</span>
          </div>

          <div className="info-row">
            <span className="label">🎖️ Статус:</span>
            <span className="value">
              {user.is_admin ? '⚙️ Администратор' : '👤 Пользователь'}
              {user.is_partner && ' | 💼 Партнёр'}
            </span>
          </div>
        </div>

        {message && <div className="success-message">{message}</div>}
        {error && <div className="error-message">{error}</div>}

        <div className="profile-actions">
          {isEditing ? (
            <>
              <button 
                className="action-btn"
                onClick={handleSaveEdit}
                disabled={loading}
              >
                {loading ? '⏳ Сохранение...' : '💾 Сохранить'}
              </button>
              <button 
                className="action-btn"
                onClick={() => setIsEditing(false)}
              >
                ❌ Отмена
              </button>
            </>
          ) : (
            <>
              <button 
                className="action-btn"
                onClick={() => setIsEditing(true)}
              >
                ✏️ Изменить данные
              </button>
              <button 
                className="action-btn danger"
                onClick={handleLogout}
              >
                🚪 Выход
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
