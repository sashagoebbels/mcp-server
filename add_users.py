import sys
sys.path.insert(0, '.')
import server

# Add a user
user_id = server.next_user_id
server.next_user_id += 1

server.users_db[user_id] = {
   'id': user_id,
   'username': 'sasha_the_great',
   'email': 'sasha@test.com',
   'hardware_inventory': 'Lenovo 16\", 64GB RAM, 1TB SSD'
}

print('✅ User added successfully!')
print(f'User ID: {user_id}')
print(f'Username: {server.users_db[user_id]["username"]}')
print(f'Email: {server.users_db[user_id]["email"]}')
print(f'Hardware: {server.users_db[user_id]["hardware_inventory"]}')
print(f'\nTotal users in database: {len(server.users_db)}')