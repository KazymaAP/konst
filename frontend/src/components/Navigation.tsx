import { Link, useLocation } from 'react-router-dom'

export default function Navigation({ user, cartCount }: any) {
  const location = useLocation()

  const isActive = (path: string) => location.pathname === path ? 'active' : ''

  return (
    <nav className="navigation">
      <div className="nav-container">
        <Link to="/" className="logo">
          🤖 ModularBot
        </Link>

        <div className="nav-menu">
          <Link to="/" className={`nav-link ${isActive('/')}`}>
            Каталог
          </Link>

          <Link to="/cart" className={`nav-link ${isActive('/cart')}`}>
            🛒 Корзина {cartCount > 0 && `(${cartCount})`}
          </Link>

          <Link to="/orders" className={`nav-link ${isActive('/orders')}`}>
            📦 Заказы
          </Link>

          <Link to="/faq" className={`nav-link ${isActive('/faq')}`}>
            ❓ FAQ
          </Link>

          {user?.is_admin && (
            <Link to="/admin" className={`nav-link admin ${isActive('/admin')}`}>
              👑 Админ
            </Link>
          )}

          {user?.is_partner && (
            <Link to="/partner" className={`nav-link partner ${isActive('/partner')}`}>
              💰 Партнёр
            </Link>
          )}

          <Link to="/profile" className={`nav-link ${isActive('/profile')}`}>
            👤
          </Link>
        </div>
      </div>
    </nav>
  )
}
