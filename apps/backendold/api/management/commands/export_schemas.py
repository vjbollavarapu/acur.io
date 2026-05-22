"""
Management command to export OpenAPI schemas for public and tenant APIs.
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from django.urls import reverse
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.settings import spectacular_settings
import os
import yaml


class Command(BaseCommand):
    help = 'Export OpenAPI schemas for public and tenant APIs'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            type=str,
            default='docs/schemas',
            help='Directory to save the schema files (default: docs/schemas)'
        )
        parser.add_argument(
            '--format',
            type=str,
            choices=['yaml', 'json'],
            default='yaml',
            help='Output format (default: yaml)'
        )

    def handle(self, *args, **options):
        output_dir = options['output_dir']
        output_format = options['format']
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        # Export public schema
        self.export_public_schema(output_dir, output_format)
        
        # Export tenant schema
        self.export_tenant_schema(output_dir, output_format)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully exported schemas to {output_dir}/'
            )
        )

    def export_public_schema(self, output_dir, output_format):
        """Export public API schema"""
        try:
            from drf_spectacular.generators import SchemaGenerator
            from django.conf import settings
            from django.urls import reverse
            
            # Create schema generator for public APIs
            generator = SchemaGenerator(
                title='Acurio Public API',
                description='Public APIs for Acurio platform - no authentication required',
                version='1.0.0',
                urlconf='api.public_urls',
            )
            
            # Create a mock request
            from django.test import RequestFactory
            factory = RequestFactory()
            request = factory.get('/api/public/schema/')
            
            # Generate schema
            schema = generator.get_schema(request=request, public=True)
            
            # Save schema
            filename = f'public-schema.{output_format}'
            filepath = os.path.join(output_dir, filename)
            
            if output_format == 'yaml':
                with open(filepath, 'w') as f:
                    yaml.dump(schema, f, default_flow_style=False, sort_keys=False)
            else:  # json
                import json
                with open(filepath, 'w') as f:
                    json.dump(schema, f, indent=2)
            
            self.stdout.write(
                self.style.SUCCESS(f'Exported public schema to {filepath}')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error exporting public schema: {e}')
            )

    def export_tenant_schema(self, output_dir, output_format):
        """Export tenant API schema"""
        try:
            from drf_spectacular.generators import SchemaGenerator
            from django.conf import settings
            from django.urls import reverse
            
            # Create schema generator for tenant APIs
            generator = SchemaGenerator(
                title='Acurio Tenant API',
                description='Tenant-specific APIs for Acurio platform - JWT authentication and tenant context required',
                version='1.0.0',
                urlconf='api.tenant_urls',
            )
            
            # Create a mock request
            from django.test import RequestFactory
            factory = RequestFactory()
            request = factory.get('/api/tenant/schema/')
            
            # Generate schema
            schema = generator.get_schema(request=request, public=True)
            
            # Save schema
            filename = f'tenant-schema.{output_format}'
            filepath = os.path.join(output_dir, filename)
            
            if output_format == 'yaml':
                with open(filepath, 'w') as f:
                    yaml.dump(schema, f, default_flow_style=False, sort_keys=False)
            else:  # json
                import json
                with open(filepath, 'w') as f:
                    json.dump(schema, f, indent=2)
            
            self.stdout.write(
                self.style.SUCCESS(f'Exported tenant schema to {filepath}')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error exporting tenant schema: {e}')
            )
