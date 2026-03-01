import SustainabilityWeek from './components/SustainabilityWeek'
import DigitalTwinDashboard from './components/twin/DigitalTwinDashboard'

function App() {
  return (
    <main className="app-shell">
      <DigitalTwinDashboard />
      <hr className="app-divider" />
      <SustainabilityWeek />
    </main>
  )
}

export default App
