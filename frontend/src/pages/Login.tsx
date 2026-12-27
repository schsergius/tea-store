import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../stores/auth'
import { api } from '../api/client'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '../components/ui/card'
import { Input } from '../components/ui/input'
import { Button } from '../components/ui/button'
import { Label } from '../components/ui/label'
import { useToast } from '../components/ui/toast'
import { Mail, Lock } from 'lucide-react'

export default function Login() {
  const navigate = useNavigate()
  const { setAuth } = useAuth()
  const { toast } = useToast()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    try {
      const res = await api.post('/auth/login', { username, password })
      setAuth(res.data.access_token, { ...res.data.user, id: res.data.user.id || '' })
      navigate('/')
      toast({ title: 'Успешный вход' })
    } catch (err: any) {
      toast({ title: 'Ошибка входа', description: err.response?.data?.detail || 'Неверные учетные данные', variant: 'destructive' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50">
      <Card className="w-full max-w-md">
        <CardHeader className="space-y-1">
          <CardTitle>Вход в админку</CardTitle>
          <CardDescription>Управление магазином чая</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-2">
              <Label>Имя пользователя</Label>
              <div className="flex items-center gap-2 pl-8">
                <Mail className="h-4 w-4 text-muted-foreground" />
                <Input placeholder="admin" value={username} onChange={(e) => setUsername(e.target.value)} className="pl-0" />
              </div>
            </div>
            <div className="space-y-2">
              <Label>Пароль</Label>
              <div className="flex items-center gap-2 pl-8">
                <Lock className="h-4 w-4 text-muted-foreground" />
                <Input type="password" value={password} onChange={(e) => setPassword(e.target.value)} className="pl-0" />
              </div>
            </div>
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? 'Вход...' : 'Войти'}
            </Button>
          </form>
        </CardContent>
        <CardFooter className="flex flex-col space-y-2">
          <p className="text-sm text-muted-foreground center">
            Тестовый админ: admin / admin
          </p>
        </CardFooter>
      </Card>
    </div>
  )
}
