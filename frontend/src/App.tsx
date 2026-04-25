import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { getApiUrl } from './utils/api';

// Pages
import CatalogPage from './pages/CatalogPage';
import CartPage from './pages/CartPage';
import CheckoutPage from './pages/CheckoutPage';
import OrdersPage from './pages/OrdersPage';
import ProfilePage from './pages/ProfilePage';
import FaqPage from './pages/FaqPage';
import AdminPanel from './pages/AdminPanel';
import PartnerCabinet from './pages/PartnerCabinet';

// Components
import Navigation from './components/Navigation';

// Styles
import './styles/styles.css';
import './styles/pages.css';

interface User {
  id: number;
  telegram_id: number;
  first_name: string;
  username?: string;
  token: string;
  is_admin?: boolean;
  is_partner?: boolean;
}

interface CartItem {
  id: number;
  name: string;
  price: number;
  category: string;
  description: string;
  active: boolean;
}

const App: React.FC = () => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [cart, setCart] = useState<CartItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  // Функция для безопасного чтения из storage
  const safeGetItem = (key: string): string | null => {
    try {
      return localStorage.getItem(key) || sessionStorage.getItem(key);
    } catch (e) {
      try {
        return sessionStorage.getItem(key);
      } catch {
        console.warn(`Не удалось получить ${key} из storage`);
        return null;
      }
    }
  };
  
  // Функция для безопасного сохранения
  const safeSetItem = (key: string, value: string): void => {
    try {
      localStorage.setItem(key, value);
    } catch (e) {
      try {
        sessionStorage.setItem(key, value);
      } catch {
        console.warn(`Не удалось сохранить ${key} в storage`);
      }
    }
  };

  // Инициализация приложения
  useEffect(() => {
    const initializeApp = async () => {
      try {
        // Получить Telegram WebApp инициализационные данные
        let tg: any = null;
        if (typeof window !== 'undefined' && (window as any).Telegram) {
          tg = (window as any).Telegram.WebApp;
          tg.ready();
          tg.expand();
        }

        let savedUser = safeGetItem('user');
        let savedToken = safeGetItem('token');
        let savedCart = safeGetItem('cart');

        if (savedUser && savedToken) {
          const userData = JSON.parse(savedUser);
          setUser({ ...userData, token: savedToken });
        } else if (tg && tg.initData) {
          // Если нет сохранённых данных, но есть Telegram WebApp
          // Попытаться аутентифицировать через API
          const initData = new URLSearchParams(tg.initData);
          const user_str = initData.get('user');
          
          if (user_str) {
            const telegramUser = JSON.parse(user_str);
            await authenticateUser(telegramUser);
          }
        } else if (!tg || !tg.initData) {
          // Режим разработки в браузере - создать фейкового пользователя
          const demoUser: User = {
            id: 1,
            telegram_id: 123456789,
            first_name: 'Demo Admin',
            username: 'demo_admin',
            token: 'demo_token_' + Date.now(),
            is_admin: true,
            is_partner: true,
          };
          setUser(demoUser);
          safeSetItem('user', JSON.stringify(demoUser));
          safeSetItem('token', demoUser.token);
        }

        // Загрузить корзину
        if (savedCart) {
          setCart(JSON.parse(savedCart));
        }

        setLoading(false);
      } catch (err: any) {
        console.error('Initialization error:', err);
        setError('Ошибка инициализации приложения');
        setLoading(false);
      }
    };

    initializeApp();
  }, []);

  // Аутентификация пользователя
  const authenticateUser = async (telegramUser: any) => {
    try {
      const response = await fetch(
        `${getApiUrl()}/api/auth`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            telegram_id: telegramUser.id,
            first_name: telegramUser.first_name,
            username: telegramUser.username,
          }),
        }
      );

      if (!response.ok) throw new Error('Auth failed');

      const data = await response.json();
      const userData = {
        id: data.user_id,
        telegram_id: data.telegram_id,
        first_name: data.first_name || telegramUser.first_name,
        username: data.username || telegramUser.username,
        token: data.token,
        created_at: data.created_at,
        is_admin: data.is_admin,
      };

      setUser(userData);
      safeSetItem('user', JSON.stringify(userData));
      safeSetItem('token', data.token);
    } catch (err) {
      console.error('Authentication error:', err);
      setError('Ошибка аутентификации');
    }
  };

  // Добавить товар в корзину
  const addToCart = (item: CartItem) => {
    const newCart = [...cart, item];
    setCart(newCart);
    safeSetItem('cart', JSON.stringify(newCart));
  };

  // Удалить товар из корзины
  const removeFromCart = (id: number) => {
    const newCart = cart.filter(item => item.id !== id);
    setCart(newCart);
    safeSetItem('cart', JSON.stringify(newCart));
  };

  // Очистить корзину
  const clearCart = () => {
    setCart([]);
    try {
      localStorage.removeItem('cart');
      sessionStorage.removeItem('cart');
    } catch (e) {
      console.warn('Не удалось очистить cart из storage');
    }
  };

  if (loading) {
    return (
      <div className="app-loading">
        <div className="spinner"></div>
        <p>Загрузка приложения...</p>
      </div>
    );
  }

  if (error && !user) {
    return (
      <div className="app-error">
        <h2>Ошибка</h2>
        <p>{error}</p>
      </div>
    );
  }

  return (
    <Router>
      <div className="app">
        {user ? (
          <>
            <Navigation cartCount={cart.length} userName={user.first_name} user={user} />
            <div className="app-content">
              <Routes>
                <Route
                  path="/"
                  element={
                    <CatalogPage cart={cart} onAddToCart={addToCart} user={user} />
                  }
                />
                <Route
                  path="/cart"
                  element={
                    <CartPage
                      cart={cart}
                      onRemoveFromCart={removeFromCart}
                      onClearCart={clearCart}
                      user={user}
                    />
                  }
                />
                <Route
                  path="/checkout"
                  element={
                    <CheckoutPage cart={cart} user={user} onClearCart={clearCart} />
                  }
                />
                <Route
                  path="/orders"
                  element={<OrdersPage user={user} />}
                />
                <Route
                  path="/profile"
                  element={<ProfilePage user={user} onLogout={() => setUser(null)} />}
                />
                <Route
                  path="/faq"
                  element={<FaqPage />}
                />
                {user.is_admin && (
                  <Route
                    path="/admin"
                    element={<AdminPanel user={user} />}
                  />
                )}
                {user.is_partner && (
                  <Route
                    path="/partner"
                    element={<PartnerCabinet user={user} />}
                  />
                )}
                <Route path="*" element={<Navigate to="/" />} />
              </Routes>
            </div>
          </>
        ) : (
          <div className="app-auth-required">
            <h2>Требуется авторизация</h2>
            <p>Откройте это приложение через Telegram Mini App</p>
          </div>
        )}
      </div>
    </Router>
  );
};

export default App;
