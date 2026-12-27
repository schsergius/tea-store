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

export default function Products() {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [slug, setSlug] = useState('')
  const [categoryId, setCategoryId] = useState('')
  const [editing, setEditing] = useState<string | null>(null)
  const [variants, setVariants] = useState<{ weight: number; price: number; sku: string }[]>([{ weight: 100, price: 100, sku: '' }])
  const queryClient = useQueryClient()
  const refetchProducts = () => queryClient.invalidateQueries({ queryKey: ['products'] })

  const { data: products, isLoading } = useQuery({
    queryKey: ['products'],
    queryFn: async () => (await api.get('/products')).data,
  })
  const { data: categories } = useQuery({ queryKey: ['categories'], queryFn: async () => (await api.get('/categories')).data })

  function addVariant() { setVariants([...variants, { weight: 100, price: 100, sku: '' }]) }
  function removeVariant(i: number) { setVariants(variants.filter((_, idx) => idx !== i)) }

  async function save() {
    const payload = {
      name, slug, category_id: categoryId,
      variants: variants.map(v => ({ name: `${v.weight} г`, weight_grams: v.weight, unit: 'г', price: v.price, sku: v.sku || undefined, is_active: true })),
    }
    if (editing) await api.patch(`/products/${editing}`, payload)
    else await api.post('/products', payload)
    setOpen(false); setName(''); setSlug(''); setCategoryId(''); setVariants([{ weight: 100, price: 100, sku: '' }]); setEditing(null)
    queryClient.invalidateQueries({ queryKey: ['products'] })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Товары</h1>
        <Button onClick={() => { setEditing(null); setName(''); setSlug(''); setCategoryId(''); setVariants([{ weight: 100, price: 100, sku: '' }]); setOpen(true) }}>Добавить товар</Button>
      </div>
      <Card>
        <CardHeader><CardTitle>Каталог товаров</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Название</TableHead><TableHead>Категория</TableHead><TableHead>Фасовки</TableHead><TableHead>Активен</TableHead><TableHead>Действия</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(isLoading ? [] : (products || [])).map((p: any) => (
                <TableRow key={p.id}>
                  <TableCell>{p.name}</TableCell><TableCell>{p.category?.name || p.category_id}</TableCell>
                  <TableCell>{(p.variants || []).map((v: any) => v.name).join(', ')}</TableCell>
                  <TableCell><Badge variant={p.is_active ? 'default' : 'secondary'}>{p.is_active ? 'Да' : 'Нет'}</Badge></TableCell>
                  <TableCell>
                    <Button size="sm" onClick={() => { setEditing(p.id); setName(p.name); setSlug(p.slug); setCategoryId(p.category_id); setVariants((p.variants || []).map((v: any) => ({ weight: v.weight_grams, price: Number(v.price), sku: v.sku || '' }))); setOpen(true) }}>Ред.</Button>
                    <Button size="sm" variant="outline" onClick={() => { api.delete(`/products/${p.id}`).then(refetchProducts); }}>Удалить</Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>{editing ? 'Редактировать' : 'Новый'} товар</DialogTitle>
          </DialogHeader>
          <form onSubmit={(e) => { e.preventDefault(); save() }} className="space-y-3 pt-4">
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Название</label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Slug</label><Input value={slug} onChange={(e) => setSlug(e.target.value)} /></div>
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Категория</label>
              <select className="border border-gray-300 rounded px-2 py-2 text-sm" value={categoryId} onChange={(e) => setCategoryId(e.target.value)}>
                <option value="">Выберите категорию</option>
                {(categories || []).map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <Separator />
            <div className="space-y-1"><label className="text-xs font-medium text-muted-foreground block">Фасовки (вес г, цена, SKU)</label>
              <div className="space-y-2">
                {variants.map((v, i) => (
                  <div key={i} className="grid grid-cols-4 gap-2 items-end">
                    <Input type="number" value={v.weight} onChange={(e) => { const n = [...variants]; n[i].weight = Number(e.target.value); setVariants(n) }} />
                    <Input type="number" value={v.price} onChange={(e) => { const n = [...variants]; n[i].price = Number(e.target.value); setVariants(n) }} />
                    <Input value={v.sku} onChange={(e) => { const n = [...variants]; n[i].sku = e.target.value; setVariants(n) }} />
                    <Button size="sm" variant="destructive" onClick={() => removeVariant(i)}>×</Button>
                  </div>
                ))}
                <Button size="sm" variant="outline" onClick={addVariant}>+ Фасовка</Button>
              </div>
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
