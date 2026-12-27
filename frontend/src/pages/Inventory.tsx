import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Badge } from '../components/ui/badge'
import { Separator } from '../components/ui/separator'

export default function Inventory() {
  const [storeId, setStoreId] = useState('')
  const [delta, setDelta] = useState('')
  const [reason, setReason] = useState('')
  const queryClient = useQueryClient()

  const { data: items, isLoading } = useQuery({
    queryKey: ['inventory', storeId],
    queryFn: async () => (await api.get(`/inventory?store_id=${storeId || ''}`)).data,
    enabled: !!storeId,
  })
  const { data: stores } = useQuery({ queryKey: ['stores'], queryFn: async () => (await api.get('/stores')).data })

  async function adjust() {
    const variantId = prompt('Введите ID фасовки (variant_id):')
    if (!variantId) return
    await api.post('/inventory/adjust', { variant_id: variantId, quantity: Number(delta || 0), reason })
    setDelta(''); setReason('')
    queryClient.invalidateQueries({ queryKey: ['inventory', storeId] })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-xl font-semibold">Складские остатки</h1>
        <div className="flex items-center gap-2">
          <label className="text-xs font-medium text-muted-foreground">Магазин</label>
          <select className="border border-gray-300 rounded px-2 py-2 text-sm" value={storeId} onChange={(e) => setStoreId(e.target.value)}>
            <option value="">Все магазины</option>
            {(stores || []).map((s: any) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
        </div>
      </div>
      <Card>
        <CardHeader><CardTitle>Остатки по вариантам</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Магазин</TableHead><TableHead>Фасовка</TableHead><TableHead>Количество</TableHead><TableHead>Зарезервировано</TableHead><TableHead>Доступно</TableHead><TableHead>Мин. остаток</TableHead><TableHead>Статус</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (items || [])).map((i: any) => (
                <TableRow key={i.id}>
                  <TableCell>{i.store_id}</TableCell><TableCell>{i.variant_id}</TableCell>
                  <TableCell>{i.quantity}</TableCell><TableCell>{i.reserved_quantity}</TableCell>
                  <TableCell><Badge variant={i.available <= 5 ? 'destructive' : 'default'}>{i.available}</Badge></TableCell>
                  <TableCell>{i.min_stock_alert}</TableCell>
                  <TableCell><Badge variant={i.available <= i.min_stock_alert ? 'destructive' : 'secondary'}>{i.available <= i.min_stock_alert ? 'Низкий' : 'ОК'}</Badge></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Корректировка остатка</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Изменение (+/-)</label><Input type="number" value={delta} onChange={(e) => setDelta(e.target.value)} /></div>
          <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Причина</label><Input value={reason} onChange={(e) => setReason(e.target.value)} /></div>
          <Button onClick={adjust}>Применить корректировку</Button>
        </CardContent>
      </Card>
    </div>
  )
}
