'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, AlertTriangle } from 'lucide-react';

// Types
interface TaxFiling {
  id: string;
  period: string;
  jurisdiction: string;
  tax_type: string;
  liability_amount: string;
  status: 'draft' | 'submitted' | 'approved' | 'rejected';
  due_date: string;
  submitted_date?: string;
  description?: string;
  created_at: string;
  updated_at: string;
  tenant_id: string;
}

interface TaxFilingFormProps {
  initialData?: TaxFiling | null;
  onSubmit: (data: Partial<TaxFiling>) => Promise<void>;
  onCancel: () => void;
}

export function TaxFilingForm({ initialData, onSubmit, onCancel }: TaxFilingFormProps) {
  const [formData, setFormData] = useState({
    period: '',
    jurisdiction: '',
    tax_type: '',
    liability_amount: '',
    due_date: '',
    description: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});

  // Initialize form with initial data
  useEffect(() => {
    if (initialData) {
      setFormData({
        period: initialData.period || '',
        jurisdiction: initialData.jurisdiction || '',
        tax_type: initialData.tax_type || '',
        liability_amount: initialData.liability_amount || '',
        due_date: initialData.due_date ? initialData.due_date.split('T')[0] : '',
        description: initialData.description || '',
      });
    }
  }, [initialData]);

  // Handle input changes
  const handleInputChange = (field: string, value: string) => {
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

    if (!formData.period.trim()) {
      newErrors.period = 'Period is required';
    }

    if (!formData.jurisdiction.trim()) {
      newErrors.jurisdiction = 'Jurisdiction is required';
    }

    if (!formData.tax_type.trim()) {
      newErrors.tax_type = 'Tax type is required';
    }

    if (!formData.liability_amount.trim()) {
      newErrors.liability_amount = 'Liability amount is required';
    } else {
      const amountValue = parseFloat(formData.liability_amount);
      if (isNaN(amountValue) || amountValue < 0) {
        newErrors.liability_amount = 'Liability amount must be a positive number';
      }
    }

    if (!formData.due_date) {
      newErrors.due_date = 'Due date is required';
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
        period: formData.period.trim(),
        jurisdiction: formData.jurisdiction.trim(),
        tax_type: formData.tax_type.trim(),
        liability_amount: formData.liability_amount,
        due_date: formData.due_date,
        description: formData.description.trim() || null,
        status: 'draft' as const, // New filings start as draft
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
        {/* Period */}
        <div className="space-y-2">
          <Label htmlFor="period">Period *</Label>
          <Input
            id="period"
            value={formData.period}
            onChange={(e) => handleInputChange('period', e.target.value)}
            placeholder="e.g., Q1 2024, January 2024, 2024"
            className={errors.period ? 'border-red-500' : ''}
          />
          {errors.period && (
            <p className="text-sm text-red-500">{errors.period}</p>
          )}
        </div>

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
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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

        {/* Liability Amount */}
        <div className="space-y-2">
          <Label htmlFor="liability_amount">Liability Amount ($) *</Label>
          <Input
            id="liability_amount"
            type="number"
            step="0.01"
            min="0"
            value={formData.liability_amount}
            onChange={(e) => handleInputChange('liability_amount', e.target.value)}
            placeholder="e.g., 1000.00"
            className={errors.liability_amount ? 'border-red-500' : ''}
          />
          {errors.liability_amount && (
            <p className="text-sm text-red-500">{errors.liability_amount}</p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Due Date */}
        <div className="space-y-2">
          <Label htmlFor="due_date">Due Date *</Label>
          <Input
            id="due_date"
            type="date"
            value={formData.due_date}
            onChange={(e) => handleInputChange('due_date', e.target.value)}
            className={errors.due_date ? 'border-red-500' : ''}
          />
          {errors.due_date && (
            <p className="text-sm text-red-500">{errors.due_date}</p>
          )}
        </div>

        {/* Status (Read-only for new filings) */}
        <div className="space-y-2">
          <Label htmlFor="status">Status</Label>
          <Input
            id="status"
            value={initialData ? initialData.status : 'Draft'}
            disabled
            className="bg-gray-50"
          />
          <p className="text-xs text-gray-500">
            New filings start as draft. Status will be updated when submitted.
          </p>
        </div>
      </div>

      {/* Description */}
      <div className="space-y-2">
        <Label htmlFor="description">Description (Optional)</Label>
        <Textarea
          id="description"
          value={formData.description}
          onChange={(e) => handleInputChange('description', e.target.value)}
          placeholder="Additional details about this tax filing..."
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
            initialData ? 'Update Filing' : 'Create Filing'
          )}
        </Button>
      </div>
    </form>
  );
}
