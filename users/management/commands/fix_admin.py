from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

class Command(BaseCommand):
    help = 'Fix admin user role to ensure proper admin permissions'

    def handle(self, *args, **options):
        self.stdout.write("🔍 Checking admin user...")
        
        try:
            # Get the admin user
            admin_user = User.objects.get(username='admin')
            self.stdout.write(f"✅ Found admin user: {admin_user.username}")
            self.stdout.write(f"   Role: {admin_user.role}")
            self.stdout.write(f"   Is admin: {admin_user.is_admin}")
            self.stdout.write(f"   Is superuser: {admin_user.is_superuser}")
            self.stdout.write(f"   Is staff: {admin_user.is_staff}")
            
            # Check if role needs to be fixed
            if admin_user.role != 'admin':
                self.stdout.write("⚠️  Admin user role is not 'admin', fixing...")
                admin_user.role = 'admin'
                admin_user.save()
                self.stdout.write("✅ Fixed admin user role to 'admin'")
                self.stdout.write(f"   New role: {admin_user.role}")
                self.stdout.write(f"   Is admin: {admin_user.is_admin}")
            else:
                self.stdout.write("✅ Admin user role is already correct")
                
        except User.DoesNotExist:
            self.stdout.write("❌ Admin user not found")
            self.stdout.write("🔧 Creating admin user...")
            
            try:
                # Create admin user
                admin_user = User.objects.create_user(
                    username='admin',
                    email='admin@example.com',
                    password='admin123',
                    role='admin',
                    is_superuser=True,
                    is_staff=True
                )
                self.stdout.write("✅ Created admin user successfully")
                self.stdout.write(f"   Username: {admin_user.username}")
                self.stdout.write(f"   Role: {admin_user.role}")
                self.stdout.write(f"   Is admin: {admin_user.is_admin}")
            except Exception as e:
                self.stdout.write(f"❌ Error creating admin user: {str(e)}")
                
        except Exception as e:
            self.stdout.write(f"❌ Error checking admin user: {str(e)}")
        
        self.stdout.write("✅ Admin user check completed!") 