# PulteGroup 职位爬虫

从 PulteGroup 招聘网站抓取职位信息并保存到CSV文件。

## 安装

```bash
pip install -r requirements.txt
```

## 使用

抓取所有职位：
```bash
python pultegroup_job_scraper.py
```

搜索特定关键词：
```bash
python pultegroup_job_scraper.py "manager"
```

指定输出文件：
```bash
python pultegroup_job_scraper.py "developer" "jobs.csv"
```

## 输出格式

CSV文件包含以下字段：
- job_id: 职位ID
- title: 职位名称
- location: 工作地点
- posted_date: 发布日期
- external_path: 详情页路径
- full_url: 完整URL

## 技术说明

使用HTTP POST请求调用 PulteGroup 的内部API：
`https://pultegroup.wd1.myworkdayjobs.com/wday/cxs/pultegroup/PGI/jobs`

每页最多返回20个职位，脚本会自动处理分页。为避免对服务器造成压力，请求间隔设置为1秒。