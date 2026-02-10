
from flask import Flask, render_template
import boto3
from collections import OrderedDict

BUCKET = 'images.growtracker.ryomo.cloud'
REGION = 'ap-northeast-1'
CLOUDFRONT_DOMAIN = 'https://images.growtracker.ryomo.cloud'

s3 = boto3.client('s3', region_name=REGION)
app = Flask(__name__)

@app.route('/')
def index():
    # S3からリストを取得
    image_data = {}

    while True:
        # バケット内を参照
        params = {'Bucket': BUCKET}
        resp = s3.list_objects_v2(**params)
        # S3内のオブジェクトを取得
        for obj in resp.get('Contents',[]):
            # オブジェクトのキーを取り出す
            key = obj['Key']
            parts = key.split('/')
            if len(parts) >= 3:
                # キーを変数に格納
                id_, date, filename = parts[:3]
                # CloudFront経由でアクセス可能な画像URLを生成
                url = f'{CLOUDFRONT_DOMAIN}/{id_}/{date}/{filename}'
                # id, date, url を image_data に格納
                image_data.setdefault(id_, {}).setdefault(date, []).append(url)
        else:
            break 
        
    # 文字列処理(文字列⇒inf)
    def safe_int(x:str):
        try:
            return int(x)
        except ValueError:
            return float('inf')

    # データをソートしてimage_data_sortedに格納（ID→日付→URL）
    image_data_sorted = {
    id_: {
        date_key: sorted(url_list)\
        for date_key, url_list in sorted(image_data[id_].items())
    }
    for id_ in sorted(image_data, key=safe_int)
}


    # クライアントにURLを打ち込まれるとindexを返す
    # image_dataも渡す
    return render_template('index.html', image_data=image_data_sorted)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)