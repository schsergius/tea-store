import * as React from 'react'
import { X } from 'lucide-react'
import { cn } from './utils'

type ToastVariant = 'default' | 'destructive'

interface ToastItem {
  id: string
  title: string
  description?: string
  variant: ToastVariant
}

interface ToastState {
  toasts: ToastItem[]
  add: (item: Omit<ToastItem, 'id'>) => void
  remove: (id: string) => void
}

const ToastContext = React.createContext<ToastState | null>(null)

export function useToast() {
  const ctx = React.useContext(ToastContext)
  if (!ctx) throw new Error('useToast must be used within ToastProvider')
  const { toasts, add, remove } = ctx
  const toast = (item: Omit<ToastItem, 'id'>) => {
    const id = Math.random().toString(36).slice(2, 9)
    add({ ...item, id })
    setTimeout(() => remove(id), 4000)
  }
  return { toast }
}

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = React.useState<ToastItem[]>([])
  const add = React.useCallback((item: Omit<ToastItem, 'id'>) => {
    setToasts((t) => [...t, { ...item, id: Math.random().toString(36).slice(2, 9) }])
  }, [])
  const remove = React.useCallback((id: string) => setToasts((t) => t.filter((x) => x.id !== id)), [])
  return (
    <ToastContext.Provider value={{ toasts, add, remove }}>
      {children}
      <div className="fixed top-0 z-[100] flex max-h-screen w-full flex-col-reverse p-4 sm:bottom-0 sm:right-0 sm:top-4 sm:p-0">
        {toasts.map((t) => (
          <Toast key={t.id} item={t} onRemove={() => remove(t.id)} />
        ))}
      </div>
    </ToastContext.Provider>
  )
}

interface ToastProps { item: ToastItem; onRemove: () => void }
export function Toast({ item, onRemove }: ToastProps) {
  const border = item.variant === 'destructive' ? 'border-destructive' : 'border-border'
  const bg = item.variant === 'destructive' ? 'bg-destructive/90' : 'bg-background'
  const text = item.variant === 'destructive' ? 'text-destructive-foreground' : 'text-foreground'
  return (
    <div className={cn('group border rounded-md p-4 shadow-lg animate-in fade-in slide-in-from-right-2 duration-300', border, bg, text)}>
      <div className="flex justify-between items-start">
        <div className="flex-1">
          <h3 className="text-sm font-semibold">{item.title}</h3>
          {item.description && <p className="text-sm text-muted-foreground">{item.description}</p>}
        </div>
        <button
          onClick={onRemove}
          className="rounded-sm opacity-30 group-hover:opacity-100 hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring"
          aria-label="Закрыть"
        >
          <X className="h-4 w-4" />
        </button>
      </div>
    </div>
  )
}

export type { ToastProps }
