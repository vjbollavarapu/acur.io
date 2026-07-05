import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { FileText, Download, Calendar } from "lucide-react"

const reports = [
  {
    title: "Q1 2024 Compliance Summary",
    type: "Quarterly Report",
    entities: 2847,
    generated: "2024-03-15",
    status: "Available",
    size: "2.4 MB",
  },
  {
    title: "Violation Analysis Report",
    type: "Special Report",
    entities: 23,
    generated: "2024-03-14",
    status: "Available",
    size: "856 KB",
  },
  {
    title: "Jurisdiction Comparison",
    type: "Analytics Report",
    entities: 2847,
    generated: "2024-03-12",
    status: "Available",
    size: "1.8 MB",
  },
  {
    title: "Risk Assessment Matrix",
    type: "Risk Report",
    entities: 2847,
    generated: "2024-03-10",
    status: "Available",
    size: "3.2 MB",
  },
]

export function RegulatoryReports() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Regulatory Reports</CardTitle>
        <CardDescription>Generated compliance and oversight reports</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {reports.map((report, index) => (
          <div key={index} className="p-3 rounded-lg border border-border">
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center space-x-2">
                <FileText className="h-4 w-4 text-primary" />
                <h4 className="text-sm font-medium text-foreground">{report.title}</h4>
              </div>
              <Badge variant="outline" className="text-xs">
                {report.type}
              </Badge>
            </div>
            <div className="text-xs text-muted-foreground space-y-1 mb-3">
              <div className="flex items-center space-x-1">
                <span>{report.entities} entities</span>
                <span>•</span>
                <span>{report.size}</span>
              </div>
              <div className="flex items-center space-x-1">
                <Calendar className="h-3 w-3" />
                <span>Generated {report.generated}</span>
              </div>
            </div>
            <div className="flex items-center justify-between">
              <Badge variant="secondary" className="bg-green-100 text-green-800 text-xs">
                {report.status}
              </Badge>
              <Button variant="outline" size="sm" className="text-xs bg-transparent">
                <Download className="h-3 w-3 mr-1" />
                Download
              </Button>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
