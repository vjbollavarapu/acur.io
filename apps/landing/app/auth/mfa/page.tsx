'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { authApi, tokenManager } from '@/lib/api';
import { Loader2, Smartphone, Mail, Shield, CheckCircle, AlertTriangle } from 'lucide-react';

interface MFAConfig {
  qr_code: string;
  secret: string;
  backup_codes: string[];
}

export default function MFAPage() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState('setup');
  const [mfaCode, setMfaCode] = useState('');
  const [emailCode, setEmailCode] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [mfaConfig, setMfaConfig] = useState<MFAConfig | null>(null);
  const [isMfaEnabled, setIsMfaEnabled] = useState(false);

  useEffect(() => {
    if (!tokenManager.isAuthenticated()) {
      router.push('/auth/login');
      return;
    }

    checkMFAStatus();
  }, [router]);

  const checkMFAStatus = async () => {
    try {
      // Check if MFA is already enabled
      const token = tokenManager.getAccessToken();
      if (token) {
        const payload = JSON.parse(atob(token.split('.')[1]));
        setIsMfaEnabled(payload.mfa_enabled || false);
      }
    } catch (err) {
      console.error('Error checking MFA status:', err);
    }
  };

  const handleEnableMFA = async () => {
    setIsLoading(true);
    setError('');

    try {
      const response = await authApi.enableMFA();
      setMfaConfig(response.data);
      setActiveTab('verify');
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to enable MFA. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleVerifyMFA = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      await authApi.verifyMFA(mfaCode);
      setSuccess('MFA has been successfully enabled!');
      setIsMfaEnabled(true);
      setActiveTab('backup');
    } catch (err: any) {
      setError(err.response?.data?.message || 'Invalid MFA code. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDisableMFA = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      await authApi.disableMFA(mfaCode);
      setSuccess('MFA has been successfully disabled!');
      setIsMfaEnabled(false);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Failed to disable MFA. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setSuccess('Copied to clipboard!');
    setTimeout(() => setSuccess(''), 2000);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <h2 className="mt-6 text-3xl font-extrabold text-gray-900">
            Multi-Factor Authentication
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            Secure your account with an additional layer of protection
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Shield className="h-5 w-5" />
              <span>MFA Settings</span>
            </CardTitle>
            <CardDescription>
              {isMfaEnabled ? 'Manage your MFA settings' : 'Set up multi-factor authentication for your account'}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {error && (
              <Alert variant="destructive" className="mb-4">
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}

            {success && (
              <Alert className="mb-4 border-green-200 bg-green-50">
                <CheckCircle className="h-4 w-4 text-green-600" />
                <AlertDescription className="text-green-800">{success}</AlertDescription>
              </Alert>
            )}

            {!isMfaEnabled ? (
              <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                <TabsList className="grid w-full grid-cols-2">
                  <TabsTrigger value="setup">Setup MFA</TabsTrigger>
                  <TabsTrigger value="verify" disabled={!mfaConfig}>Verify</TabsTrigger>
                </TabsList>

                <TabsContent value="setup" className="space-y-4">
                  <div className="text-center space-y-4">
                    <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-blue-100">
                      <Smartphone className="h-6 w-6 text-blue-600" />
                    </div>
                    <div>
                      <h3 className="text-lg font-medium text-gray-900">Set up Authenticator App</h3>
                      <p className="text-sm text-gray-500">
                        Use an authenticator app like Google Authenticator or Authy to generate codes
                      </p>
                    </div>
                    <Button onClick={handleEnableMFA} disabled={isLoading} className="w-full">
                      {isLoading ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Setting up...
                        </>
                      ) : (
                        'Enable MFA'
                      )}
                    </Button>
                  </div>
                </TabsContent>

                <TabsContent value="verify" className="space-y-4">
                  {mfaConfig && (
                    <>
                      <div className="text-center space-y-4">
                        <div className="mx-auto">
                          <img 
                            src={mfaConfig.qr_code} 
                            alt="QR Code for MFA setup" 
                            className="mx-auto border rounded"
                          />
                        </div>
                        <div>
                          <h3 className="text-lg font-medium text-gray-900">Scan QR Code</h3>
                          <p className="text-sm text-gray-500">
                            Scan this QR code with your authenticator app
                          </p>
                        </div>
                        <div className="space-y-2">
                          <Label htmlFor="secret">Or enter this secret key manually:</Label>
                          <div className="flex space-x-2">
                            <Input
                              id="secret"
                              value={mfaConfig.secret}
                              readOnly
                              className="font-mono text-sm"
                            />
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => copyToClipboard(mfaConfig.secret)}
                            >
                              Copy
                            </Button>
                          </div>
                        </div>
                      </div>

                      <form onSubmit={handleVerifyMFA} className="space-y-4">
                        <div className="space-y-2">
                          <Label htmlFor="mfa_code">Enter 6-digit code</Label>
                          <Input
                            id="mfa_code"
                            value={mfaCode}
                            onChange={(e) => setMfaCode(e.target.value)}
                            placeholder="000000"
                            maxLength={6}
                            className="text-center text-lg tracking-widest"
                          />
                        </div>
                        <Button type="submit" className="w-full" disabled={isLoading || mfaCode.length !== 6}>
                          {isLoading ? (
                            <>
                              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                              Verifying...
                            </>
                          ) : (
                            'Verify & Enable MFA'
                          )}
                        </Button>
                      </form>
                    </>
                  )}
                </TabsContent>
              </Tabs>
            ) : (
              <div className="space-y-4">
                <div className="text-center space-y-4">
                  <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-green-100">
                    <CheckCircle className="h-6 w-6 text-green-600" />
                  </div>
                  <div>
                    <h3 className="text-lg font-medium text-gray-900">MFA is Enabled</h3>
                    <p className="text-sm text-gray-500">
                      Your account is protected with multi-factor authentication
                    </p>
                  </div>
                </div>

                <div className="space-y-4">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900 mb-2">Backup Codes</h4>
                    <p className="text-xs text-gray-500 mb-2">
                      Save these backup codes in a safe place. You can use them to access your account if you lose your authenticator device.
                    </p>
                    {mfaConfig?.backup_codes && (
                      <div className="bg-gray-50 p-3 rounded border">
                        <div className="grid grid-cols-2 gap-2 text-sm font-mono">
                          {mfaConfig.backup_codes.map((code, index) => (
                            <div key={index} className="text-center">{code}</div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  <form onSubmit={handleDisableMFA} className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="disable_code">Enter MFA code to disable</Label>
                      <Input
                        id="disable_code"
                        value={mfaCode}
                        onChange={(e) => setMfaCode(e.target.value)}
                        placeholder="000000"
                        maxLength={6}
                        className="text-center text-lg tracking-widest"
                      />
                    </div>
                    <Button 
                      type="submit" 
                      variant="destructive" 
                      className="w-full" 
                      disabled={isLoading || mfaCode.length !== 6}
                    >
                      {isLoading ? (
                        <>
                          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                          Disabling...
                        </>
                      ) : (
                        'Disable MFA'
                      )}
                    </Button>
                  </form>
                </div>
              </div>
            )}

            <div className="mt-6 text-center">
              <Button
                variant="link"
                onClick={() => router.push('/dashboard')}
                className="text-sm"
              >
                Back to Dashboard
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
