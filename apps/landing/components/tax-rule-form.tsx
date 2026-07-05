'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Switch } from '@/components/ui/switch';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, AlertTriangle } from 'lucide-react';

// Types
interface TaxRule {
  id: string;
  jurisdiction: string;
  tax_type: string;
  rate: number;
  effective_date: string;
  expiry_date?: string;
  description: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  tenant_id: string;
}

interface TaxRuleFormProps {
  initialData?: TaxRule | null;
  onSubmit: (data: Partial<TaxRule>) => Promise<void>;
  onCancel: () => void;
}

export function TaxRuleForm({ initialData, onSubmit, onCancel }: TaxRuleFormProps) {
  const [formData, setFormData] = useState({
    jurisdiction: '',
    tax_type: '',
    rate: '',
    effective_date: '',
    expiry_date: '',
    description: '',
    is_active: true,
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});

  // Initialize form with initial data
  useEffect(() => {
    if (initialData) {
      setFormData({
        jurisdiction: initialData.jurisdiction || '',
        tax_type: initialData.tax_type || '',
        rate: initialData.rate ? (initialData.rate * 100).toString() : '',
        effective_date: initialData.effective_date ? initialData.effective_date.split('T')[0] : '',
        expiry_date: initialData.expiry_date ? initialData.expiry_date.split('T')[0] : '',
        description: initialData.description || '',
        is_active: initialData.is_active ?? true,
      });
    }
  }, [initialData]);

  // Handle input changes
  const handleInputChange = (field: string, value: string | boolean) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
    
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors(prev => ({
        ...prev,
        [field]: ''
      }));
    }
  };

  // Validate form
  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.jurisdiction.trim()) {
      newErrors.jurisdiction = 'Jurisdiction is required';
    }

    if (!formData.tax_type.trim()) {
      newErrors.tax_type = 'Tax type is required';
    }

    if (!formData.rate.trim()) {
      newErrors.rate = 'Rate is required';
    } else {
      const rateValue = parseFloat(formData.rate);
      if (isNaN(rateValue) || rateValue < 0 || rateValue > 100) {
        newErrors.rate = 'Rate must be between 0 and 100';
      }
    }

    if (!formData.effective_date) {
      newErrors.effective_date = 'Effective date is required';
    }

    if (formData.expiry_date && formData.effective_date) {
      const effectiveDate = new Date(formData.effective_date);
      const expiryDate = new Date(formData.expiry_date);
      if (expiryDate <= effectiveDate) {
        newErrors.expiry_date = 'Expiry date must be after effective date';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Handle form submission
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setIsSubmitting(true);
    try {
      const submitData = {
        jurisdiction: formData.jurisdiction.trim(),
        tax_type: formData.tax_type.trim(),
        rate: parseFloat(formData.rate) / 100, // Convert percentage to decimal
        effective_date: formData.effective_date,
        expiry_date: formData.expiry_date || null,
        description: formData.description.trim(),
        is_active: formData.is_active,
      };

      await onSubmit(submitData);
    } catch (error) {
      console.error('Form submission error:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Jurisdiction */}
        <div className="space-y-2">
          <Label htmlFor="jurisdiction">Jurisdiction *</Label>
          <Input
            id="jurisdiction"
            value={formData.jurisdiction}
            onChange={(e) => handleInputChange('jurisdiction', e.target.value)}
            placeholder="e.g., California, New York, Federal"
            className={errors.jurisdiction ? 'border-red-500' : ''}
          />
          {errors.jurisdiction && (
            <p className="text-sm text-red-500">{errors.jurisdiction}</p>
          )}
        </div>

        {/* Tax Type */}
        <div className="space-y-2">
          <Label htmlFor="tax_type">Tax Type *</Label>
          <Input
            id="tax_type"
            value={formData.tax_type}
            onChange={(e) => handleInputChange('tax_type', e.target.value)}
            placeholder="e.g., Income Tax, Sales Tax, Property Tax"
            className={errors.tax_type ? 'border-red-500' : ''}
          />
          {errors.tax_type && (
            <p className="text-sm text-red-500">{errors.tax_type}</p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Rate */}
        <div className="space-y-2">
          <Label htmlFor="rate">Rate (%) *</Label>
          <Input
            id="rate"
            type="number"
            step="0.01"
            min="0"
            max="100"
            value={formData.rate}
            onChange={(e) => handleInputChange('rate', e.target.value)}
            placeholder="e.g., 7.5"
            className={errors.rate ? 'border-red-500' : ''}
          />
          {errors.rate && (
            <p className="text-sm text-red-500">{errors.rate}</p>
          )}
        </div>

        {/* Active Status */}
        <div className="space-y-2">
          <Label htmlFor="is_active">Status</Label>
          <div className="flex items-center space-x-2">
            <Switch
              id="is_active"
              checked={formData.is_active}
              onCheckedChange={(checked) => handleInputChange('is_active', checked)}
            />
            <Label htmlFor="is_active" className="text-sm">
              {formData.is_active ? 'Active' : 'Inactive'}
            </Label>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Effective Date */}
        <div className="space-y-2">
          <Label htmlFor="effective_date">Effective Date *</Label>
          <Input
            id="effective_date"
            type="date"
            value={formData.effective_date}
            onChange={(e) => handleInputChange('effective_date', e.target.value)}
            className={errors.effective_date ? 'border-red-500' : ''}
          />
          {errors.effective_date && (
            <p className="text-sm text-red-500">{errors.effective_date}</p>
          )}
        </div>

        {/* Expiry Date */}
        <div className="space-y-2">
          <Label htmlFor="expiry_date">Expiry Date (Optional)</Label>
          <Input
            id="expiry_date"
            type="date"
            value={formData.expiry_date}
            onChange={(e) => handleInputChange('expiry_date', e.target.value)}
            className={errors.expiry_date ? 'border-red-500' : ''}
          />
          {errors.expiry_date && (
            <p className="text-sm text-red-500">{errors.expiry_date}</p>
          )}
        </div>
      </div>

      {/* Description */}
      <div className="space-y-2">
        <Label htmlFor="description">Description</Label>
        <Textarea
          id="description"
          value={formData.description}
          onChange={(e) => handleInputChange('description', e.target.value)}
          placeholder="Additional details about this tax rule..."
          rows={3}
        />
      </div>

      {/* Form Actions */}
      <div className="flex items-center justify-end space-x-2 pt-4 border-t">
        <Button
          type="button"
          variant="outline"
          onClick={onCancel}
          disabled={isSubmitting}
        >
          Cancel
        </Button>
        <Button
          type="submit"
          disabled={isSubmitting}
        >
          {isSubmitting ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              {initialData ? 'Updating...' : 'Creating...'}
            </>
          ) : (
            initialData ? 'Update Rule' : 'Create Rule'
          )}
        </Button>
      </div>
    </form>
  );
}
