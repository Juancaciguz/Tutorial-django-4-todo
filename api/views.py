from rest_framework import generics, permissions
from .serializers import ToDoSerializer,  ToDoToggleCompleteSerializer
from todo.models import ToDo
from django.db import IntegrityError
from django.contrib.auth.models import User
from rest_framework.parsers import JSONParser
from rest_framework.authtoken.models import Token
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate

class TodoListCreate(generics.ListCreateAPIView):
# ListAPIView requires two mandatory attributes, serializer_class and
# queryset.
# We specify TodoSerializer which we have earlier implemented
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user).order_by('-created')
    def perform_create(self, serializer):
        #serializer holds a django model
        serializer.save(user=self.request.user)

class TodoRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self):
        user = self.request.user
        # user can only update, delete own posts
        return ToDo.objects.filter(user=user) 
    
class TodoToggleComplete(generics.UpdateAPIView):
    serializer_class = ToDoToggleCompleteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user)

    def perform_update(self,serializer):
        serializer.instance.completed=not(serializer.instance.completed)
        serializer.save() 

@csrf_exempt
def signup(request):
    # Solo acepta solicitudes POST
    if request.method == 'POST':
        try:
            data = JSONParser().parse(request)  # data es un diccionario
            
            # Crea un nuevo usuario
            user = User.objects.create_user(
                username=data['username'],
                password=data['password']
            )
            user.save()
            
            # Crea un token de autenticación para el nuevo usuario
            token = Token.objects.create(user=user)
            
            return JsonResponse({'token': str(token)}, status=201)
        
        except IntegrityError:
            # Maneja el caso en que el nombre de usuario ya existe
            return JsonResponse(
                {'error': 'username taken. choose another username'},
                status=400)
        except Exception:
             # Maneja errores de formato de datos (ej. falta username o password)
            return JsonResponse({'error': 'Invalid request body or missing data'}, status=400)

    # Maneja cualquier método que no sea POST (ej. GET), que causó tu error 500
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def login(request):
    # Solo acepta solicitudes POST
    if request.method == 'POST':
        data = JSONParser().parse(request)
        
        # Autentica al usuario
        user = authenticate(
            request,
            username=data['username'],
            password=data['password']
        )
        
        if user is None:
            # Si la autenticación falla
            return JsonResponse(
                {'error': 'unable to login. check username and password'}, 
                status=400)
        else:
            # Si la autenticación es exitosa, retorna el token del usuario
            try:
                # Intenta obtener el token existente
                token = Token.objects.get(user=user)
            except Token.DoesNotExist:
                # Si no existe, crea uno nuevo (aunque el flujo normal es que exista)
                token = Token.objects.create(user=user)
            
            return JsonResponse({'token': str(token)}, status=201)
            
    # Maneja cualquier método que no sea POST
    return JsonResponse({'error': 'Method not allowed'}, status=405)