import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Button } from '../components/ui/button'
import { Badge } from '../components/ui/badge'

export default function Users() {
  const { data: users, isLoading } = useQuery({
    queryKey: ['users'],
    queryFn: async () => (await api.get('/users')).data,
  })
  const queryClient = useQueryClient()

  async function toggleBlock(id: string, blocked: boolean) {
    await api.patch(`/users/${id}/block`)
    queryClient.invalidateQueries({ queryKey: ['users'] })
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Пользователи (Telegram)</h1>
      <Card>
        <CardHeader><CardTitle>Список пользователей</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Telegram ID</TableHead><TableHead>Имя пользователя</TableHead><TableHead>Город</TableHead><TableHead>Заказов</TableHead><TableHead>Заблокирован</TableHead><TableHead>Действие</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (users || [])).map((u: any) => (
                <TableRow key={u.id}>
                  <TableCell>{u.telegram_id || '-'}</TableCell>
                  <TableCell>{u.username || u.first_name || '-'}</TableCell>
                  <TableCell>{u.selected_city_id || '-'}</TableCell>
                  <TableCell>{u.orders_count || 0}</TableCell>
                  <TableCell><Badge variant={u.is_blocked ? 'destructive' : 'secondary'}>{u.is_blocked ? 'Да' : 'Нет'}</Badge></TableCell>
                  <TableCell>
                    <Button size="sm" onClick={() => toggleBlock(u.id, u.is_blocked)}>
                      {u.is_blocked ? 'Разблокировать' : 'Заблокировать'}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
