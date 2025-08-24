# ///////////////////////////////////////////////////////////////////////////
# @file: run.sh
# @time-created: 2023/02/20
# ///////////////////////////////////////////////////////////////////////////

# export FLASK_APP=services/application
# flask run --host=0.0.0.0 --port=9000 

docker build -t application -f services/application/Dockerfile services/application
docker build -t account -f services/account/Dockerfile services/account
docker build -t booking -f services/booking/Dockerfile services/booking

docker-compose up
