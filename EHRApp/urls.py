from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
	       path('DoctorLogin.html', views.DoctorLogin, name="DoctorLogin"), 
	       path('PatientLogin.html', views.PatientLogin, name="PatientLogin"), 
	       path('Register.html', views.Register, name="Register"),
	       path('Signup', views.Signup, name="Signup"),
	       path('DoctorLoginAction', views.DoctorLoginAction, name="DoctorLoginAction"),
	       path('PatientLoginAction', views.PatientLoginAction, name="PatientLoginAction"),
	       path('CreateEHR.html', views.CreateEHR, name="CreateEHR"),
	       path('CreateEHRAction', views.CreateEHRAction, name="CreateEHRAction"),
	       path('ViewEHR', views.ViewEHR, name="ViewEHR"),
	       path('WritePrescription', views.WritePrescription, name="WritePrescription"),
	       path('WritePrescriptionAction', views.WritePrescriptionAction, name="WritePrescriptionAction"),
	       path('ConfirmEHR', views.ConfirmEHR, name="ConfirmEHR"),
	       path('ConfirmEHRAction', views.ConfirmEHRAction, name="ConfirmEHRAction"),
	       path('Graph', views.Graph, name="Graph"),
	       path('TrainML', views.TrainML, name="TrainML"),
]