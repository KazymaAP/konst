import { Link, useLocation } from 'react-router-dom'

export default function Navigation({ user, cartCount }: any) {
  const location = useLocation()

  const isActive = (path: string) => location.pathname === path ? 'active' : ''

  return (
    <nav className="navigation">
      <div className="nav-container">
        <Link to="/" className="logo">
          <span className="logo-icon">🤖</span>
          <span className="logo-text">ModularBot</span>
        </Link>

        <div className="nav-menu">
          <Link to="/" className={`nav-link ${isActive('/')}`}>
            <span className="nav-icon">📚</span>
            <span className="nav-text">Каталог</span>
          </Link>

          <Link to="/cart" className={`nav-link ${isActive('/cart')}`}>
            <span className="nav-icon">🛒</span>
            <span className="nav-text">Корзина</span>
            {cartCount > 0 && <span className="badge">{cartCount}</span>}
          </Link>

          <Link to="/orders" className={`nav-link ${isActive('/orders')}`}>
            <span className="nav-icon">📦</span>
            <span className="nav-text">Заказы</span>
          </Link>

          <Link to="/faq" className={`nav-link ${isActive('/faq')}`}>
            <span className="nav-icon">❓</span>
            <span className="nav-text">Справка</span>
          </Link>

          {user?.is_admin && (
            <Link to="/admin" className={`nav-link admin-link ${isActive('/admin')}`}>
              <span className="nav-icon">⚙️</span>
              <span className="nav-text">Админ</span>
            </Link>
          )}

          {user?.is_partner && (
            <Link to="/partner" className={`nav-link partner-link ${isActive('/partner')}`}>
              <span className="nav-icon">💼</span>
              <span className="nav-text">Партнёр</span>
            </Link>
          )}

          <Link to="/profile" className={`nav-link ${isActive('/profile')}`}>
            <span className="nav-icon">👤</span>
            <span className="nav-text">Профиль</span>
          </Link>
        </div>
      </div>
    </nav>
  )
}
