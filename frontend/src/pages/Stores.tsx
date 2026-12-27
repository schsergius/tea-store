import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '../components/ui/dialog'
import { Badge } from '../components/ui/badge'

export default function Stores() {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [address, setAddress] = useState('')
  const [cityId, setCityId] = useState('')
  const [editing, setEditing] = useState<string | null>(null)
  const queryClient = useQueryClient()
  const refetchStores = () => queryClient.invalidateQueries({ queryKey: ['stores'] })

  const { data: stores, isLoading: sLoading } = useQuery({
    queryKey: ['stores'],
    queryFn: async () => (await api.get('/stores')).data,
  })
  const { data: cities } = useQuery({ queryKey: ['cities'], queryFn: async () => (await api.get('/cities')).data })

  async function save() {
    if (editing) await api.patch(`/stores/${editing}`, { name, address, city_id: cityId })
    else await api.post('/stores', { name, address, city_id: cityId, is_active: true })
    setOpen(false); setName(''); setAddress(''); setCityId(''); setEditing(null)
    queryClient.invalidateQueries({ queryKey: ['stores'] })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Магазины</h1>
        <Button onClick={() => { setEditing(null); setName(''); setAddress(''); setCityId(''); setOpen(true) }}>Добавить магазин</Button>
      </div>
      <Card>
        <CardHeader><CardTitle>Список магазинов</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead><TableHead>Город</TableHead><TableHead>Адрес</TableHead><TableHead>Активен</TableHead><TableHead>Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (stores || [])).map((s: any) => (
                <TableRow key={s.id}>
                  <TableCell>{s.name}</TableCell><TableCell>{s.city?.name || s.city_id}</TableCell><TableCell>{s.address}</TableCell>
                  <TableCell><Badge variant={s.is_active ? 'default' : 'secondary'}>{s.is_active ? 'Да' : 'Нет'}</Badge></TableCell>
                  <TableCell>
                    <Button size="sm" onClick={() => { setEditing(s.id); setName(s.name); setAddress(s.address); setCityId(s.city_id); setOpen(true) }}>Ред.</Button>
                    <Button size="sm" variant="outline" onClick={() => { api.delete(`/stores/${s.id}`).then(refetchStores); }}>Удалить</Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{editing ? 'Редактировать' : 'Новый'} магазин</DialogTitle>
          </DialogHeader>
          <form onSubmit={(e) => { e.preventDefault(); save() }} className="space-y-3 pt-4">
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Название</label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Город</label>
              <select className="border border-gray-300 rounded px-2 py-2 text-sm" value={cityId} onChange={(e) => setCityId(e.target.value)}>
                <option value="">Выберите город</option>
                {(cities || []).map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Адрес</label><Input value={address} onChange={(e) => setAddress(e.target.value)} /></div>
          </form>
          <DialogFooter>
            <Button onClick={() => setOpen(false)} variant="outline">Отмена</Button>
            <Button onClick={save}>Сохранить</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
