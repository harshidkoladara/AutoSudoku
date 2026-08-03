from django.shortcuts import render, HttpResponse
import urllib.request
from .models import SessionSet
import cv2
from .sudukoMain import sudokuMain
import json

def index(request):
    if not request.session.get('id'):
        request.session['id'] = SessionSet.objects.create().id
    return render(request, 'index.html')



def snap_image(request):
    if request.method == 'POST':
        image_data = request.POST['image']
        response = urllib.request.urlopen(image_data)
        id = request.session.get('id')
        
        static_dir = './main/static/images'
        os.makedirs(static_dir, exist_ok=True)
        
        image_path = f'{static_dir}/{id}.jpg'
        with open(image_path, 'wb') as f:
            f.write(response.file.read())

        try:
            solved_img, result_img = sudokuMain(image_path)
            cv2.imwrite(f'{static_dir}/{id}sol.jpg', solved_img)
            cv2.imwrite(f'{static_dir}/{id}result.jpg', result_img)
        except Exception as e:
            # Fallback in case of failures (e.g. OpenCV / TensorFlow errors)
            print(f"Error processing image: {e}")
            fallback_img = cv2.imread(image_path)
            if fallback_img is None:
                fallback_img = np.zeros((450, 450, 3), np.uint8)
            cv2.imwrite(f'{static_dir}/{id}sol.jpg', fallback_img)
            cv2.imwrite(f'{static_dir}/{id}result.jpg', fallback_img)
        
        return HttpResponse(json.dumps(id))
