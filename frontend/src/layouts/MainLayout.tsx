import { useState } from 'react'
import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../stores/auth'
import {
  LayoutDashboard, Users, Store, Package, ShoppingCart, DollarSign, Settings as SettingsIcon,
  LogOut, Menu, ChevronRight, Building2
} from 'lucide-react'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '../components/ui/dropdown-menu'

const navItems = [
  { name: 'Дашборд', href: '/', icon: LayoutDashboard },
  { name: 'Города', href: '/cities', icon: Building2 },
  { name: 'Магазины', href: '/stores', icon: Store },
  { name: 'Категории', href: '/categories', icon: Package },
  { name: 'Товары', href: '/products', icon: Package },
  { name: 'Склад', href: '/inventory', icon: ShoppingCart },
  { name: 'Заказы', href: '/orders', icon: ShoppingCart },
  { name: 'Платежи', href: '/payments', icon: DollarSign },
  { name: 'Пользователи', href: '/users', icon: Users },
  { name: 'Настройки', href: '/settings', icon: SettingsIcon },
]

export default function MainLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [userMenuOpen, setUserMenuOpen] = useState(false)

  return (
    <div className="flex h-screen bg-gray-50">
      <aside className={`hidden lg:flex w-64 flex-col border-r border-gray-200 bg-white transition-all duration-300 ${!sidebarOpen ? 'w-16' : ''}`}>
        <div className="h-14 flex items-center justify-center px-4 border-b border-gray-200">
          <span className="font-bold text-tea-600 tracking-tight">Tea<span className="text-tea-900">Store</span></span>
        </div>
        <nav className="flex-1 px-2 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon
            return (
              <NavLink
                key={item.name}
                to={item.href}
                className={({ isActive }) =>
                  `flex items-center rounded-xl px-3 py-2 text-sm font-medium transition-colors ${
                    isActive ? 'bg-tea-100 text-tea-700' : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                  }`
                }
              >
                <Icon className="mr-3 h-5 w-5" />
                {sidebarOpen && item.name}
              </NavLink>
            )
          })}
        </nav>
        <div className="p-3 border-t border-gray-200">
          <DropdownMenu open={userMenuOpen} onOpenChange={setUserMenuOpen}>
            <DropdownMenuTrigger asChild>
              <Button variant="outline" size="sm" className="w-full justify-between">
                {user?.username || 'Админ'}
                <ChevronRight className="h-4 w-4 shrink-0 ml-2 opacity-50" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onSelect={() => logout()}>Выйти</DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </aside>

      <div className="flex flex-col flex-1 overflow-hidden relative">
        <div className="absolute top-0 left-0 z-20 lg:hidden p-4">
          <Button variant="ghost" size="icon" onClick={() => setSidebarOpen((o) => !o)}>
            <Menu className="h-5 w-5" />
          </Button>
        </div>
        <main className="flex-1 overflow-y-auto p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
