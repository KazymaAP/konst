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

  const proceedToCheckout = () => {
    if (cart.length === 0) {
      alert('Добавьте модули в корзину')
      return
    }
    navigate('/checkout')
  }

  return (
    <div className="cart-page">
      <h1>Ваша корзина</h1>

      {cart.length === 0 ? (
        <div className="empty-cart">
          <p>Корзина пуста</p>
          <button onClick={() => navigate('/')}>Вернуться к каталогу</button>
        </div>
      ) : (
        <div className="cart-content">
          <div className="cart-items">
            {cart.map(module => (
              <div key={module.id} className="cart-item">
                <div className="item-info">
                  <h4>{module.name}</h4>
                  <p className="item-category">{module.category}</p>
                  <p className="item-price">{module.price} ₽</p>
                </div>
                <button
                  className="remove-btn"
                  onClick={() => onRemoveFromCart(module.id)}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>

          <div className="cart-summary">
            <div className="summary-row">
              <span>Модулей:</span>
              <strong>{cart.length}</strong>
            </div>
            
            <div className="summary-row">
              <span>Сумма:</span>
              <strong>{total} ₽</strong>
            </div>

            {autoDiscount > 0 && (
              <div className="summary-row discount">
                <span>Скидка ({autoDiscount}%):</span>
                <strong className="discount-value">-{Math.round(total * autoDiscount / 100)} ₽</strong>
              </div>
            )}

            <div className="promocode-section">
              <input
                type="text"
                placeholder="Промокод"
                value={promocode}
                onChange={(e) => setPromocode(e.target.value)}
                className="promo-input"
              />
              <button onClick={applyPromocode} className="apply-promo">
                Применить
              </button>
            </div>

            <div className="summary-row total">
              <span>ИТОГО:</span>
              <strong>{finalPrice.toFixed(0)} ₽</strong>
            </div>

            <button
              className="proceed-btn"
              onClick={proceedToCheckout}
            >
              Оформить заказ
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
