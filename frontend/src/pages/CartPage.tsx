import React, { useState } from 'react'
import { getApiUrl } from '../utils/api'
import { useNavigate } from 'react-router-dom'

interface Module {
  id: number
  name: string
  price: number
  category?: string
}

interface Props {
  cart: Module[]
  onRemoveFromCart: (id: number) => void
  onClearCart: () => void
  user: any
}

export default function CartPage({ cart, onRemoveFromCart, onClearCart, user }: Props) {
  const [promocode, setPromocode] = useState('')
  const [discount, setDiscount] = useState(0)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const total = cart.reduce((sum, m) => sum + m.price, 0)
  
  // Скидка по кол-ву
  let autoDiscount = 0
  if (cart.length >= 5) autoDiscount = 20
  else if (cart.length >= 3) autoDiscount = 10

  const finalDiscount = Math.max(autoDiscount, discount)
  const finalPrice = total * (1 - finalDiscount / 100)

  const applyPromocode = async () => {
    if (!promocode) {
      setError('Введите промокод')
      return
    }
    
    setError('')
    // Проверка промокода на бэкенде будет при создании заказа
    setDiscount(15)
  }

  const handleClearCart = () => {
    if (window.confirm('Вы уверены? Все модули будут удалены из корзины')) {
      onClearCart()
    }
  }

  const proceedToCheckout = () => {
    if (cart.length === 0) {
      alert('Добавьте модули в корзину')
      return
    }
    navigate('/checkout')
  }

  return (
    <div className="cart-page">
      <div className="cart-header">
        <h1>🛒 Ваша корзина</h1>
        {cart.length > 0 && <p className="cart-subtitle">Модулей в корзине: <strong>{cart.length}</strong></p>}
      </div>

      {cart.length === 0 ? (
        <div className="empty-cart">
          <div className="empty-icon">📭</div>
          <p className="empty-text">Корзина пуста</p>
          <p className="empty-hint">Вернитесь в каталог и добавьте нужные модули</p>
          <button className="back-btn" onClick={() => navigate('/')}>Перейти в каталог</button>
        </div>
      ) : (
        <div className="cart-content">
          <div className="cart-items">
            <div className="items-header">
              <h3>Выбранные модули</h3>
              <button 
                className="clear-cart-btn"
                onClick={handleClearCart}
                title="Очистить корзину"
              >
                🗑️ Очистить
              </button>
            </div>
            {cart.map(module => (
              <div key={module.id} className="cart-item">
                <div className="item-info">
                  <h4 className="item-name">{module.name}</h4>
                  <p className="item-category">Категория: <span>{module.category}</span></p>
                  <p className="item-price">💰 {module.price} ₽</p>
                </div>
                <button
                  className="remove-btn"
                  onClick={() => onRemoveFromCart(module.id)}
                  title="Удалить из корзины"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>

          <div className="cart-summary">
            <h3>📊 Итог заказа</h3>
            
            <div className="summary-row">
              <span>Количество модулей:</span>
              <strong>{cart.length}</strong>
            </div>
            
            <div className="summary-row">
              <span>Сумма без скидки:</span>
              <strong>{total} ₽</strong>
            </div>

            {autoDiscount > 0 && (
              <div className="summary-row discount">
                <span>✨ Автоскидка ({autoDiscount}%):</span>
                <strong className="discount-value">-{Math.round(total * autoDiscount / 100)} ₽</strong>
              </div>
            )}

            <div className="promocode-section">
              <label>Есть промокод?</label>
              <div className="promo-input-group">
                <input
                  type="text"
                  placeholder="Введите промокод"
                  value={promocode}
                  onChange={(e) => setPromocode(e.target.value)}
                  className="promo-input"
                />
                <button onClick={applyPromocode} className="apply-promo">
                  Применить
                </button>
              </div>
              {error && <p className="error-msg">{error}</p>}
            </div>

            <div className="summary-row total">
              <span>ИТОГО К ОПЛАТЕ:</span>
              <strong className="total-price">{finalPrice.toFixed(0)} ₽</strong>
            </div>

            <button
              className="proceed-btn"
              onClick={proceedToCheckout}
            >
              Оформить заказ →
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
