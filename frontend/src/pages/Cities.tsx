import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '../components/ui/dialog'
import { Badge } from '../components/ui/badge'

export default function Cities() {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [slug, setSlug] = useState('')
  const [editing, setEditing] = useState<string | null>(null)
  const queryClient = useQueryClient()
  const refetchCities = () => queryClient.invalidateQueries({ queryKey: ['cities'] })

  const { data: cities, isLoading } = useQuery({
    queryKey: ['cities'],
    queryFn: async () => (await api.get('/cities')).data,
  })

  async function save() {
    if (editing) await api.patch(`/cities/${editing}`, { name, slug })
    else await api.post('/cities', { name, slug, is_active: true })
    setOpen(false); setName(''); setSlug(''); setEditing(null)
    queryClient.invalidateQueries({ queryKey: ['cities'] })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Города</h1>
        <Button onClick={() => { setEditing(null); setName(''); setSlug(''); setOpen(true) }}>Добавить город</Button>
      </div>
      <Card>
        <CardHeader><CardTitle>Список городов</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead><TableHead>Slug</TableHead><TableHead>Активен</TableHead><TableHead>Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (cities || [])).map((c: any) => (
                <TableRow key={c.id}>
                  <TableCell>{c.name}</TableCell><TableCell>{c.slug}</TableCell>
                  <TableCell><Badge variant={c.is_active ? 'default' : 'secondary'}>{c.is_active ? 'Да' : 'Нет'}</Badge></TableCell>
                  <TableCell>
                    <Button size="sm" onClick={() => { setEditing(c.id); setName(c.name); setSlug(c.slug); setOpen(true) }}>Редактировать</Button>
                    <Button size="sm" variant="outline" onClick={() => { api.delete(`/cities/${c.id}`).then(refetchCities); }}>Удалить</Button>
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
            <DialogTitle>{editing ? 'Редактировать' : 'Новый'} город</DialogTitle>
            <DialogDescription>Название и идентификатор города.</DialogDescription>
          </DialogHeader>
          <form onSubmit={(e) => { e.preventDefault(); save() }} className="space-y-3 pt-4">
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Название</label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
              <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Slug</label><Input value={slug} onChange={(e) => setSlug(e.target.value)} /></div>
            </div>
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
