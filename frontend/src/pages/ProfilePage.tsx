import { useState, useEffect } from 'react'
import { getApiUrl } from '../utils/api'

interface User {
  id: number
  first_name: string
  telegram_id: number
  is_admin?: boolean
  is_partner?: boolean
}

interface Props {
  user: User
}

export default function ProfilePage({ user }: Props) {
  return (
    <div className="profile-page">
      <h1>Профиль</h1>

      <div className="profile-card">
        <div className="profile-header">
          <h2>{user.first_name}</h2>
          <p>Telegram ID: {user.telegram_id}</p>
        </div>

        <div className="profile-info">
          <div className="info-row">
            <span className="label">Зарегистрирован:</span>
            <span className="value">{new Date().toLocaleDateString('ru-RU')}</span>
          </div>

          <div className="info-row">
            <span className="label">Статус:</span>
            <span className="value">
              {user.is_admin ? '👑 Администратор' : 'Пользователь'}
              {user.is_partner && ' | 💰 Партнёр'}
            </span>
          </div>
        </div>

        <div className="profile-actions">
          <button className="action-btn">Изменить данные</button>
          <button className="action-btn danger">Выход</button>
        </div>
      </div>
    </div>
  )
}
