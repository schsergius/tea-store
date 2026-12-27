import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Badge } from '../components/ui/badge'

export default function Payments() {
  const { data: payments, isLoading } = useQuery({
    queryKey: ['payments'],
    queryFn: async () => (await api.get('/payments')).data,
  })

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Платежи</h1>
      <Card>
        <CardHeader><CardTitle>Криптовалютные платежи</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Заказ</TableHead><TableHead>Провайдер</TableHead><TableHead>Статус</TableHead><TableHead>Сумма</TableHead><TableHead>Валюта</TableHead><TableHead>Адрес</TableHead><TableHead>Tx hash</TableHead><TableHead>Создан</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (payments || [])).map((p: any) => (
                <TableRow key={p.id}>
                  <TableCell>#{p.order_id}</TableCell>
                  <TableCell>{p.provider}</TableCell>
                  <TableCell><Badge variant={p.status === 'confirmed' ? 'default' : 'outline'}>{p.status}</Badge></TableCell>
                  <TableCell>{p.pay_amount || '-'}</TableCell>
                  <TableCell>{p.pay_currency || '-'}</TableCell>
                  <TableCell className="text-xs truncate max-w-[150px]">{p.pay_address || '-'}</TableCell>
                  <TableCell className="text-xs truncate max-w-[150px]">{p.transaction_hash || '-'}</TableCell>
                  <TableCell className="text-xs">{p.created_at || '-'}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
