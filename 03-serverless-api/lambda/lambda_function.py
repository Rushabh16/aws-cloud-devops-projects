import json
import boto3
import uuid
from datetime import datetime, timezone
from decimal import Decimal

#connect to dynamodb
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('employees')

def lambda_handler(event, context):
  try:
    #get HTTP method and resource path

    request_context = event.get('requestContext', {})
    http_context = request_context.get('http',{})

    method = http_context.get('method','').upper()
    path = event.get('rawPath', '')

    #Extract request body
    body = event.get('body')
    data = json.loads(body) if body else {}

    #Create Employee
    if method == 'POST' and path == '/employees': 

      employee_id = str(uuid.uuid4())

      item = {
        'employeeId': employee_id,
        'name': data['name'],
        'department': data['department'],
        'email': data['email'],
        'createAt': datetime.now(timezone.utc).isoformat()
      }

      print("Employee item:", item)
      print("DynamoDB key schema:", table.key_schema)

      table.put_item(Item=item)

      return response(201,{
        'message': 'Employee created successfully',
        'employee': item
      })

    #Get all Employee
    elif method == 'GET' and path == '/employees':

      result = table.scan()

      return response(200, {
        'employees': result.get('Items', [])
      })

    #Get Employee by ID

    elif method == 'GET' and '/employees/' in path:

      employee_id = path.split('/')[-1]

      result = table.get_item(
        Key={'employeeId': employee_id}
      )

      if 'Item' not in result:
        return response(404, {'message': 'Employee not found'})

      return response(200, result['Item'])

    #Update employee
    elif method == 'PUT' and '/employees/' in path:
      employee_id = path.split('/')[-1]

      result = table.get_item(
        Key = {'employeeId': employee_id}
      )

      if 'Item' not in result:
        return response(404, {'message': 'Employee not found'})

      table.update_item(
        Key={'employeeId': employee_id},
        UpdateExpression= 'SET #n=:n, department=:d, email=:e',
        ExpressionAttributeNames={'#n': 'name'},
        ExpressionAttributeValues={
          ':n': data['name'],
          ':d': data['department'],
          ':e': data['email']
        }
      )

      return response(200, {
        'message': 'Employee update successfully'
      })

    #Delete Employee
    elif method == 'DELETE' and '/employees/' in path:
      employee_id = path.split('/')[-1]

      result = table.delete_item(
        Key = {'employeeId': employee_id},
        ReturnValues ='ALL_OLD'
      )

      if 'Attributes' not in result:
        return response(404, {'message': 'Employee not found'})

      return response(200, {
        'message': 'Employee deleted successfully'
      })

    else:
      return response(404, {
        'message': 'Route not found'
      })

  except KeyError as e:
    return response(400, {
      'error': f'Missing required field: {str(e)}'
    })

  except Exception as e:
    print(f'Error: {str(e)}')

    return response(500, {
      'error': 'Internal server error'
    })

def response(status_code, body):
  return{
    'statusCode': status_code,
    'headers': {
      'Content-Type': 'application/json'
    },
    'body': json.dumps(body, default=decimal_default)

  }

def decimal_default(value):

  if isinstance(value, Decimal):
    return int(value) if value % 1 == 0 else float(value)

  raise TypeError
