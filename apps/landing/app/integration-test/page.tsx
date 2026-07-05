import { IntegrationTest } from '@/src/components/IntegrationTest'

export default function IntegrationTestPage() {
  return (
    <div className="container mx-auto py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Frontend-Backend Integration Test</h1>
        <p className="text-gray-600">
          Test the integration between the frontend and backend services to ensure all APIs are working correctly.
        </p>
      </div>
      
      <IntegrationTest />
    </div>
  )
}
