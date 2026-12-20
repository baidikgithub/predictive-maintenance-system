import { Route, Routes } from 'react-router-dom'
import Layout from '../components/layout/Layout'
import Alerts from '../pages/Alerts'
import Dashboard from '../pages/Dashboard'
import MachineDetail from '../pages/MachineDetail'
import Machines from '../pages/Machines'
import NotFound from '../pages/NotFound'
import Predict from '../pages/Predict'

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="machines" element={<Machines />} />
        <Route path="machines/:id" element={<MachineDetail />} />
        <Route path="predict" element={<Predict />} />
        <Route path="alerts" element={<Alerts />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
