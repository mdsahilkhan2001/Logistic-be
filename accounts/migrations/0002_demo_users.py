from django.db import migrations


def create_demo_users(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    demo_accounts = [
        {
            'username': 'admin',
            'email': 'admin@example.com',
            'role': 'admin',
            'first_name': 'Admin',
            'last_name': 'User',
            'is_staff': True,
            'is_superuser': True,
        },
        {
            'username': 'buyer',
            'email': 'buyer@example.com',
            'role': 'buyer',
            'first_name': 'Buyer',
            'last_name': 'User',
        },
        {
            'username': 'salesman',
            'email': 'salesman@example.com',
            'role': 'salesman',
            'first_name': 'Sales',
            'last_name': 'User',
        },
        {
            'username': 'designer',
            'email': 'designer@example.com',
            'role': 'designer',
            'first_name': 'Designer',
            'last_name': 'User',
        },
    ]

    for account in demo_accounts:
        if User.objects.filter(username=account['username']).exists():
            continue

        common_kwargs = {
            'username': account['username'],
            'email': account['email'],
            'role': account['role'],
            'first_name': account.get('first_name', ''),
            'last_name': account.get('last_name', ''),
        }

        if account.get('is_superuser'):
            User.objects.create_superuser(password='password', **common_kwargs)
        else:
            user = User.objects.create_user(password='password', **common_kwargs)
            if account.get('is_staff'):
                user.is_staff = True
                user.save(update_fields=['is_staff'])


def delete_demo_users(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    usernames = ['admin', 'buyer', 'salesman', 'designer']
    User.objects.filter(username__in=usernames).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_demo_users, delete_demo_users),
    ]
