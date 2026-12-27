import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'

export default function Settings() {
  const [open, setOpen] = useState(false)
  const [key, setKey] = useState('')
  const [value, setValue] = useState('')
  const [editing, setEditing] = useState<string | null>(null)
  const queryClient = useQueryClient()

  const { data: settings, isLoading } = useQuery({
    queryKey: ['settings'],
    queryFn: async () => (await api.get('/settings')).data,
  })

  async function save() {
    if (editing) await api.patch(`/settings/${editing}`, { value })
    else await api.post('/settings', { key, value })
    setOpen(false); setKey(''); setValue(''); setEditing(null)
    queryClient.invalidateQueries({ queryKey: ['settings'] })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Настройки</h1>
        <Button onClick={() => { setEditing(null); setKey(''); setValue(''); setOpen(true) }}>Добавить настройку</Button>
      </div>
      <Card>
        <CardHeader><CardTitle>Параметры системы</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Ключ</TableHead><TableHead>Значение</TableHead><TableHead>Публичная</TableHead><TableHead>Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (settings || [])).map((s: any) => (
                <TableRow key={s.id}>
                  <TableCell>{s.key}</TableCell>
                  <TableCell className="text-xs break-all max-w-[200px]">{s.value || '-'}</TableCell>
                  <TableCell>{s.is_public ? 'Да' : 'Нет'}</TableCell>
                  <TableCell>
                    <Button size="sm" onClick={() => { setEditing(s.id); setKey(s.key); setValue(s.value || ''); setOpen(true) }}>Ред.</Button>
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
            <DialogTitle>{editing ? 'Редактировать' : 'Новая'} настройка</DialogTitle>
          </DialogHeader>
          <form onSubmit={(e) => { e.preventDefault(); save() }} className="space-y-3 pt-4">
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Ключ</label><Input value={key} onChange={(e) => setKey(e.target.value)} /></div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Значение</label><Input value={value} onChange={(e) => setValue(e.target.value)} /></div>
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
