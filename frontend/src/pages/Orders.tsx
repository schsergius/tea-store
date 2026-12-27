import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '../components/ui/dialog'
import { Badge } from '../components/ui/badge'
import { Separator } from '../components/ui/separator'

const STATUSES = ['pending_payment', 'paid', 'preparing', 'ready_for_pickup', 'completed', 'cancelled', 'expired', 'refunded']

export default function Orders() {
  const [open, setOpen] = useState(false)
  const [orderId, setOrderId] = useState('')
  const [newStatus, setNewStatus] = useState('pending_payment')
  const [comment, setComment] = useState('')
  const [viewing, setViewing] = useState<any>(null)
  const queryClient = useQueryClient()

  const { data: orders, isLoading } = useQuery({
    queryKey: ['orders'],
    queryFn: async () => (await api.get('/orders')).data,
  })

  async function changeStatus() {
    await api.patch(`/orders/${orderId}/status`, { to_status: newStatus, comment })
    setOpen(false); setOrderId(''); setComment('')
    queryClient.invalidateQueries({ queryKey: ['orders'] })
  }
  async function cancel() {
    if (!confirm('Отменить заказ и освободить резерв?')) return
    await api.post(`/orders/${orderId}/cancel`)
    setOpen(false); setOrderId('')
    queryClient.invalidateQueries({ queryKey: ['orders'] })
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Заказы</h1>
      <Card>
        <CardHeader><CardTitle>Список заказов</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Номер</TableHead><TableHead>Магазин</TableHead><TableHead>Статус</TableHead><TableHead>Оплата</TableHead><TableHead>Сумма</TableHead><TableHead>Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (orders || [])).map((o: any) => (
                <TableRow key={o.id}>
                  <TableCell>#{o.order_number}</TableCell>
                  <TableCell>{o.store_id}</TableCell>
                  <TableCell><Badge variant="outline">{o.status}</Badge></TableCell>
                  <TableCell>{o.payment_status}</TableCell>
                  <TableCell>{o.total} {o.currency}</TableCell>
                  <TableCell>
                    <div className="flex gap-1">
                      <Button size="sm" onClick={() => { setOrderId(o.id); setNewStatus(o.status); setOpen(true) }}>Статус</Button>
                      {o.status === 'pending_payment' && <Button size="sm" variant="destructive" onClick={() => { setOrderId(o.id); cancel() }}>Отменить</Button>}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {viewing && (
        <Dialog open onOpenChange={(v) => { if (!v) setViewing(null) }}>
          <DialogContent>
            <DialogHeader><DialogTitle>Заказ #{viewing.order_number}</DialogTitle></DialogHeader>
            <DialogContent>
              <div className="space-y-2">
                <div><span className="font-medium">Статус:</span> {viewing.status}</div>
                <div><span className="font-medium">Сумма:</span> {viewing.total} {viewing.currency}</div>
                <div><span className="font-medium">Оплата:</span> {viewing.payment_status}</div>
                <Separator />
                <h3 className="text-sm font-semibold">Состав:</h3>
                <ul className="list-disc pl-5 space-y-1 text-sm">
                  {(viewing.items || []).map((i: any) => <li key={i.id}>{i.product_name} — {i.variant_name} — {i.quantity} шт. — {i.total_price}</li>)}
                </ul>
              </div>
            </DialogContent>
            <DialogFooter><Button onClick={() => setViewing(null)}>Закрыть</Button></DialogFooter>
          </DialogContent>
        </Dialog>
      )}

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Изменить статус заказа</DialogTitle>
            <DialogDescription>Выберите новый статус и добавьте комментарий.</DialogDescription>
          </DialogHeader>
          <form onSubmit={(e) => { e.preventDefault(); changeStatus() }} className="space-y-3 pt-4">
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Новый статус</label>
              <select className="border border-gray-300 rounded px-2 py-2 text-sm w-full" value={newStatus} onChange={(e) => setNewStatus(e.target.value)}>
                {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Комментарий</label><Input value={comment} onChange={(e) => setComment(e.target.value)} /></div>
          </form>
          <DialogFooter>
            <Button onClick={() => setOpen(false)} variant="outline">Отмена</Button>
            <Button onClick={changeStatus}>Применить</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
