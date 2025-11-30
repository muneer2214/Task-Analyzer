from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskInputSerializer
from .scoring import compute_scores, CircularDependencyError

class AnalyzeView(APIView):
    def post(self, request):
        data = request.data.get('tasks') or request.data
        if not isinstance(data, list):
            return Response({'error':'Provide a list of tasks'}, status=400)
        strategy=request.query_params.get('strategy','smart')
        try:
            validated=[]
            for t in data:
                s=TaskInputSerializer(data=t)
                s.is_valid(raise_exception=True)
                validated.append(s.validated_data)
            results=compute_scores(validated,strategy=strategy)
            return Response({'tasks':results})
        except CircularDependencyError as e:
            return Response({'error':str(e)}, status=400)
        except Exception as e:
            return Response({'error':str(e)}, status=400)

class SuggestView(APIView):
    def post(self, request):
        tasks=request.data.get('tasks') or []
        strategy=request.query_params.get('strategy','smart')
        try:
            scored=compute_scores(tasks,strategy=strategy)
            return Response({'suggestions':scored[:3]})
        except Exception as e:
            return Response({'error':str(e)}, status=400)
