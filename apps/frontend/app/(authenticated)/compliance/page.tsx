"use client";

import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Upload, FileText, Calculator, AlertTriangle, TrendingUp, DollarSign } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from "recharts";
import { useComplianceResults, useTrialBalance, useFinancialReports } from "@/lib/hooks";
import { apiClient } from "@/lib/api-client";
import { toast } from "sonner";

interface TrialBalanceEntry {
  id: string;
  account_code: string;
  account_name: string;
  debit: number;
  credit: number;
  as_of: string;
}

interface FinancialReport {
  id: string;
  report_type: string;
  as_of: string;
  title: string;
  description: string;
  currency: string;
  is_final: boolean;
  data: any;
}

interface ComplianceResult {
  id: string;
  report_date: string;
  summary: {
    compliance_summary: Array<{
      metric: string;
      value: any;
    }>;
    confidence_score: number;
  };
  confidence_score: number;
  estimated_gst: number;
  has_anomalies: boolean;
  anomalies: Array<{
    metric: string;
    value: string;
  }>;
  analysis_type: string;
  created_at: string;
}

export default function CompliancePage() {
  const [activeTab, setActiveTab] = useState("trial-balance");
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // Fetch data using hooks
  const { data: complianceResults, mutate: mutateComplianceResults } = useComplianceResults();
  const { data: trialBalance, mutate: mutateTrialBalance } = useTrialBalance();
  const { data: financialReports, mutate: mutateFinancialReports } = useFinancialReports();

  const handleFileUpload = async (file: File, reportType: string) => {
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await apiClient.post(`/compliance/upload/${reportType.toLowerCase()}/`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      toast.success(`${reportType} data uploaded successfully!`);
      
      // Refresh data
      if (reportType === 'TRIAL_BALANCE') {
        mutateTrialBalance();
      } else {
        mutateFinancialReports();
      }
    } catch (error: any) {
      console.error('Upload error:', error);
      toast.error(error.response?.data?.detail || 'Failed to upload file');
    } finally {
      setIsUploading(false);
    }
  };

  const handleRunTaxAnalysis = async () => {
    setIsAnalyzing(true);
    try {
      const response = await apiClient.post('/compliance/run_tax_analysis/');
      toast.success('Tax analysis completed successfully!');
      mutateComplianceResults();
    } catch (error: any) {
      console.error('Analysis error:', error);
      toast.error(error.response?.data?.detail || 'Failed to run tax analysis');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const getLatestComplianceResult = (): ComplianceResult | null => {
    if (!complianceResults?.results?.length) return null;
    return complianceResults.results[0];
  };

  const getGSTTrendData = () => {
    if (!complianceResults?.results?.length) return [];
    
    return complianceResults.results
      .filter(result => result.estimated_gst !== null)
      .map(result => ({
        month: new Date(result.report_date).toLocaleDateString('en-US', { month: 'short', year: 'numeric' }),
        gst: result.estimated_gst,
        confidence: result.confidence_score * 100
      }))
      .sort((a, b) => new Date(a.month).getTime() - new Date(b.month).getTime());
  };

  const getTrialBalanceSummary = () => {
    if (!trialBalance?.results?.length) return { totalDebits: 0, totalCredits: 0, balance: 0 };
    
    const totalDebits = trialBalance.results.reduce((sum, entry) => sum + parseFloat(entry.debit.toString()), 0);
    const totalCredits = trialBalance.results.reduce((sum, entry) => sum + parseFloat(entry.credit.toString()), 0);
    const balance = totalDebits - totalCredits;
    
    return { totalDebits, totalCredits, balance };
  };

  const latestResult = getLatestComplianceResult();
  const gstTrendData = getGSTTrendData();
  const trialBalanceSummary = getTrialBalanceSummary();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Compliance Management</h1>
          <p className="text-muted-foreground">
            Manage trial balance, tax compliance, and financial reports
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            onClick={handleRunTaxAnalysis}
            disabled={isAnalyzing || !trialBalance?.results?.length}
            className="bg-blue-600 hover:bg-blue-700"
          >
            <Calculator className="mr-2 h-4 w-4" />
            {isAnalyzing ? "Analyzing..." : "Run Tax Analysis"}
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="trial-balance">Trial Balance</TabsTrigger>
          <TabsTrigger value="tax-compliance">Tax Compliance Summary</TabsTrigger>
          <TabsTrigger value="tax-forecast">Tax Forecast</TabsTrigger>
          <TabsTrigger value="financial-reports">Financial Reports</TabsTrigger>
        </TabsList>

        {/* Trial Balance Tab */}
        <TabsContent value="trial-balance" className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Debits</CardTitle>
                <DollarSign className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  ${trialBalanceSummary.totalDebits.toLocaleString()}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Credits</CardTitle>
                <DollarSign className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  ${trialBalanceSummary.totalCredits.toLocaleString()}
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Net Balance</CardTitle>
                <TrendingUp className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className={`text-2xl font-bold ${trialBalanceSummary.balance === 0 ? 'text-green-600' : 'text-red-600'}`}>
                  ${trialBalanceSummary.balance.toLocaleString()}
                </div>
                <p className="text-xs text-muted-foreground">
                  {trialBalanceSummary.balance === 0 ? 'Balanced' : 'Imbalanced'}
                </p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Entries</CardTitle>
                <FileText className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {trialBalance?.results?.length || 0}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Trial Balance Upload</CardTitle>
              <CardDescription>
                Upload your trial balance data in CSV or Excel format
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-4">
                <input
                  type="file"
                  accept=".csv,.xlsx"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) handleFileUpload(file, 'TRIAL_BALANCE');
                  }}
                  className="hidden"
                  id="trial-balance-upload"
                />
                <label htmlFor="trial-balance-upload">
                  <Button asChild disabled={isUploading}>
                    <span>
                      <Upload className="mr-2 h-4 w-4" />
                      {isUploading ? "Uploading..." : "Upload Trial Balance"}
                    </span>
                  </Button>
                </label>
                <p className="text-sm text-muted-foreground">
                  Expected columns: AccountCode, AccountName, Debit, Credit
                </p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Trial Balance Entries</CardTitle>
              <CardDescription>
                {trialBalance?.results?.length || 0} entries found
              </CardDescription>
            </CardHeader>
            <CardContent>
              {trialBalance?.results?.length ? (
                <div className="space-y-4">
                  <div className="rounded-md border">
                    <div className="overflow-x-auto">
                      <table className="w-full">
                        <thead className="bg-muted/50">
                          <tr>
                            <th className="px-4 py-3 text-left text-sm font-medium">Account Code</th>
                            <th className="px-4 py-3 text-left text-sm font-medium">Account Name</th>
                            <th className="px-4 py-3 text-right text-sm font-medium">Debit</th>
                            <th className="px-4 py-3 text-right text-sm font-medium">Credit</th>
                            <th className="px-4 py-3 text-right text-sm font-medium">Balance</th>
                          </tr>
                        </thead>
                        <tbody>
                          {trialBalance.results.map((entry: TrialBalanceEntry) => {
                            const balance = parseFloat(entry.debit.toString()) - parseFloat(entry.credit.toString());
                            return (
                              <tr key={entry.id} className="border-t">
                                <td className="px-4 py-3 text-sm font-mono">{entry.account_code}</td>
                                <td className="px-4 py-3 text-sm">{entry.account_name}</td>
                                <td className="px-4 py-3 text-right text-sm">
                                  ${parseFloat(entry.debit.toString()).toLocaleString()}
                                </td>
                                <td className="px-4 py-3 text-right text-sm">
                                  ${parseFloat(entry.credit.toString()).toLocaleString()}
                                </td>
                                <td className="px-4 py-3 text-right text-sm font-medium">
                                  <span className={balance === 0 ? 'text-green-600' : 'text-red-600'}>
                                    ${balance.toLocaleString()}
                                  </span>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-8 text-muted-foreground">
                  No trial balance data available. Upload a file to get started.
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Tax Compliance Summary Tab */}
        <TabsContent value="tax-compliance" className="space-y-6">
          {latestResult ? (
            <>
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Estimated GST</CardTitle>
                    <DollarSign className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${latestResult.estimated_gst >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      ${latestResult.estimated_gst.toLocaleString()}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {latestResult.estimated_gst >= 0 ? 'Payable' : 'Refundable'}
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Confidence Score</CardTitle>
                    <TrendingUp className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {(latestResult.confidence_score * 100).toFixed(1)}%
                    </div>
                    <Progress value={latestResult.confidence_score * 100} className="mt-2" />
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Analysis Type</CardTitle>
                    <Calculator className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold capitalize">
                      {latestResult.analysis_type.replace('_', ' ')}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {new Date(latestResult.created_at).toLocaleDateString()}
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Anomalies</CardTitle>
                    <AlertTriangle className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {latestResult.anomalies?.length || 0}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {latestResult.has_anomalies ? 'Issues detected' : 'No issues'}
                    </p>
                  </CardContent>
                </Card>
              </div>

              {latestResult.anomalies?.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <AlertTriangle className="h-5 w-5 text-orange-500" />
                      Compliance Issues
                    </CardTitle>
                    <CardDescription>
                      Issues detected in your financial data that require attention
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      {latestResult.anomalies.map((anomaly, index) => (
                        <div key={index} className="flex items-center gap-2 p-3 bg-orange-50 border border-orange-200 rounded-md">
                          <AlertTriangle className="h-4 w-4 text-orange-500" />
                          <div>
                            <p className="font-medium text-orange-800">{anomaly.metric}</p>
                            <p className="text-sm text-orange-600">{anomaly.value}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              <Card>
                <CardHeader>
                  <CardTitle>GST Payable Trend</CardTitle>
                  <CardDescription>
                    Monthly GST payable analysis over time
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {gstTrendData.length > 0 ? (
                    <div className="h-80">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={gstTrendData}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="month" />
                          <YAxis />
                          <Tooltip 
                            formatter={(value, name) => [
                              name === 'gst' ? `$${value.toLocaleString()}` : `${value}%`,
                              name === 'gst' ? 'GST Payable' : 'Confidence'
                            ]}
                          />
                          <Line 
                            type="monotone" 
                            dataKey="gst" 
                            stroke="#2563eb" 
                            strokeWidth={2}
                            dot={{ fill: '#2563eb', strokeWidth: 2, r: 4 }}
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="text-center py-8 text-muted-foreground">
                      No trend data available. Run tax analysis to generate insights.
                    </div>
                  )}
                </CardContent>
              </Card>
            </>
          ) : (
            <Card>
              <CardContent className="text-center py-8">
                <Calculator className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
                <h3 className="text-lg font-semibold mb-2">No Tax Analysis Available</h3>
                <p className="text-muted-foreground mb-4">
                  Upload trial balance data and run tax analysis to view compliance insights.
                </p>
                <Button 
                  onClick={handleRunTaxAnalysis}
                  disabled={!trialBalance?.results?.length}
                  className="bg-blue-600 hover:bg-blue-700"
                >
                  <Calculator className="mr-2 h-4 w-4" />
                  Run Tax Analysis
                </Button>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Financial Reports Tab */}
        <TabsContent value="financial-reports" className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle>Balance Sheet Upload</CardTitle>
                <CardDescription>
                  Upload your balance sheet data in CSV or Excel format
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <input
                    type="file"
                    accept=".csv,.xlsx"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) handleFileUpload(file, 'BALANCE_SHEET');
                    }}
                    className="hidden"
                    id="balance-sheet-upload"
                  />
                  <label htmlFor="balance-sheet-upload">
                    <Button asChild disabled={isUploading}>
                      <span>
                        <Upload className="mr-2 h-4 w-4" />
                        {isUploading ? "Uploading..." : "Upload Balance Sheet"}
                      </span>
                    </Button>
                  </label>
                  <p className="text-sm text-muted-foreground">
                    Expected columns: Account, Category, Amount
                  </p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Profit & Loss Upload</CardTitle>
                <CardDescription>
                  Upload your P&L data in CSV or Excel format
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <input
                    type="file"
                    accept=".csv,.xlsx"
                    onChange={(e) => {
                      const file = e.target.files?.[0];
                      if (file) handleFileUpload(file, 'PROFIT_LOSS');
                    }}
                    className="hidden"
                    id="profit-loss-upload"
                  />
                  <label htmlFor="profit-loss-upload">
                    <Button asChild disabled={isUploading}>
                      <span>
                        <Upload className="mr-2 h-4 w-4" />
                        {isUploading ? "Uploading..." : "Upload P&L"}
                      </span>
                    </Button>
                  </label>
                  <p className="text-sm text-muted-foreground">
                    Expected columns: Account, Category, Amount
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Financial Reports</CardTitle>
              <CardDescription>
                {financialReports?.results?.length || 0} reports available
              </CardDescription>
            </CardHeader>
            <CardContent>
              {financialReports?.results?.length ? (
                <div className="space-y-4">
                  {financialReports.results.map((report: FinancialReport) => (
                    <div key={report.id} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-semibold">{report.title}</h4>
                        <div className="flex items-center gap-2">
                          <Badge variant="outline">
                            {report.report_type.replace('_', ' ')}
                          </Badge>
                          {report.is_final && (
                            <Badge variant="default">Final</Badge>
                          )}
                        </div>
                      </div>
                      <p className="text-sm text-muted-foreground mb-2">
                        {report.description}
                      </p>
                      <div className="flex items-center gap-4 text-sm text-muted-foreground">
                        <span>As of: {new Date(report.as_of).toLocaleDateString()}</span>
                        <span>Currency: {report.currency}</span>
                        <span>Data points: {Object.keys(report.data).length}</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8 text-muted-foreground">
                  No financial reports available. Upload files to get started.
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Tax Forecast Tab */}
        <TabsContent value="tax-forecast" className="space-y-6">
          <div className="text-center py-8">
            <h3 className="text-lg font-semibold mb-2">Tax Forecast</h3>
            <p className="text-muted-foreground mb-4">
              AI-powered tax liability predictions and trend analysis
            </p>
            <Button asChild>
              <a href="/app/compliance/forecast">
                <TrendingUp className="mr-2 h-4 w-4" />
                Open Tax Forecast Dashboard
              </a>
            </Button>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}