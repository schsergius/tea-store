export type Role = "super_admin" | "admin" | "manager" | "store_manager"

export interface Admin {
  id: string
  email: string
  username: string
  full_name?: string
  is_active: boolean
  is_superuser: boolean
  store_id?: string
  role_id?: string
}

export interface City {
  id: string
  name: string
  slug: string
  is_active: boolean
  sort_order: number
  description?: string
}

export interface Store {
  id: string
  city_id: string
  name: string
  slug: string
  address: string
  phone?: string
  email?: string
  working_hours: string
  description?: string
  is_active: boolean
  sort_order: number
}

export interface Category {
  id: string
  name: string
  slug: string
  description?: string
  image_url?: string
  is_active: boolean
  sort_order: number
}

export interface ProductVariant {
  id: string
  product_id: string
  name: string
  weight_grams: number
  unit: string
  price: number
  sku?: string
  is_active: boolean
  sort_order: number
}

export interface Product {
  id: string
  category_id: string
  name: string
  slug: string
  description?: string
  composition?: string
  country_of_origin?: string
  brewing_recommendation?: string
  image_url?: string
  is_active: boolean
  is_featured: boolean
  sort_order: number
  variants: ProductVariant[]
}

export interface CartItem {
  id: string
  variant_id: string
  quantity: number
  price_at_add: number
}

export interface OrderItem {
  id: string
  product_name: string
  variant_name: string
  weight_grams: number
  quantity: number
  unit_price: number
  total_price: number
}

export interface Order {
  id: string
  order_number: string
  user_id: string
  store_id: string
  city_id?: string
  status: string
  payment_status: string
  currency: string
  subtotal: number
  total: number
  pickup_code?: string
  created_at: string
  items: OrderItem[]
}

export interface Payment {
  id: string
  order_id: string
  provider: string
  status: string
  pay_address?: string
  pay_amount?: number
  pay_currency?: string
  pay_network?: string
  transaction_hash?: string
  confirmed_at?: string
  created_at: string
}

export interface Stats {
  total_orders: number
  paid_orders: number
  revenue: number
  total_products: number
  low_stock_products: number
  total_stores: number
  recent_orders: any[]
  sales_by_day: any[]
}

export interface Setting {
  id: string
  key: string
  value?: string
  description?: string
  is_public: boolean
}
