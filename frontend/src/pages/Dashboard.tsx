import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '../components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table'
import { Badge } from '../components/ui/badge'
import { Users, Store, Package, ShoppingCart, DollarSign, TrendingUp, Clock } from 'lucide-react'
import { useToast } from '../components/ui/toast'

function StatCard({ title, value, icon: Icon, desc, trend }: { title: string; value: React.ReactNode; icon: any; desc: string; trend?: string }) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        {trend && <Badge variant="outline" className="text-xs">{trend}</Badge>}
      </CardHeader>
      <CardContent>
        <div className="flex items-baseline gap-2">
          <span className="text-2xl font-bold">{value}</span>
          <span className="text-xs text-muted-foreground">{desc}</span>
        </div>
        <div className="h-1 w-16 bg-gray-200 rounded-full mt-2 overflow-hidden">
          <div className="h-full bg-tea-500 w-[60%]" />
        </div>
      </CardContent>
      <CardFooter>
        <div className="flex items-center gap-2">
          <Icon className="h-4 w-4 text-muted-foreground" />
          <span className="text-xs text-muted-foreground">{desc}</span>
        </div>
      </CardFooter>
    </Card>
  )
}

export default function Dashboard() {
  const { toast } = useToast()
  const { data: stats, isLoading } = useQuery({
    queryKey: ['stats'],
    queryFn: async () => {
      const res = await api.get('/stats')
      return res.data
    },
    retry: 1,
  })

  if (isLoading) return <div className="flex h-full items-center justify-center"><div className="h-8 w-8 animate-spin rounded-full border-4 border-tea-200 border-t-tea-600" /></div>

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row gap-4">
        <StatCard title="Всего заказов" value={stats?.total_orders || 0} icon={ShoppingCart} desc="заказов в системе" />
        <StatCard title="Оплачено" value={stats?.paid_orders || 0} icon={DollarSign} desc="оплаченных заказов" />
        <StatCard title="Выручка" value={`${stats?.revenue || 0}`} icon={TrendingUp} desc="сумма оплаченных заказов" />
        <StatCard title="Товаров" value={stats?.total_products || 0} icon={Package} desc="в каталоге" />
        <StatCard title="Низкий остаток" value={stats?.low_stock_products || 0} icon={Clock} desc="требуют пополнения" />
        <StatCard title="Магазины" value={stats?.total_stores || 0} icon={Store} desc="точек продаж" />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Последние заказы</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Номер</TableHead>
                <TableHead>Статус</TableHead>
                <TableHead>Сумма</TableHead>
                <TableHead>Оплата</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {(stats?.recent_orders || []).map((o: any) => (
                <TableRow key={o.id}>
                  <TableCell>#{o.order_number}</TableCell>
                  <TableCell><Badge variant="outline">{o.status}</Badge></TableCell>
                  <TableCell>{o.total}</TableCell>
                  <TableCell>{o.payment_status}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
        <CardFooter>
          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <Clock className="h-3 w-3" />
            <span>Статистика за сегодня</span>
          </div>
        </CardFooter>
      </Card>
    </div>
  )
}
