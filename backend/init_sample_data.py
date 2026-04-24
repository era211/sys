from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.models import (
    Base, LabProfile, Teacher, ResearchDirection, ResearchAchievement,
    LabMember, TeamActivity, Server, ServerResource, ComputeTask, User
)
from datetime import date, datetime
from app.utils.auth import get_password_hash

Base.metadata.create_all(bind=engine)

def init_sample_data():
    db: Session = SessionLocal()
    try:
        print("正在初始化示例数据...")
        
        lab_profile = db.query(LabProfile).filter(LabProfile.code == "AILAB").first()
        if not lab_profile:
            lab_profile = LabProfile(
                name="人工智能与机器学习实验室",
                name_en="Artificial Intelligence and Machine Learning Lab",
                code="AILAB",
                location="计算机科学与技术学院",
                building="科研楼",
                room="A座401-408",
                established_year=2010,
                director="张明教授",
                director_title="实验室主任、博士生导师",
                contact_email="ailab@university.edu.cn",
                contact_phone="010-88888888",
                introduction="""人工智能与机器学习实验室成立于2010年，是计算机科学与技术学院下属的重点实验室之一。实验室致力于人工智能、机器学习、深度学习、计算机视觉、自然语言处理等前沿领域的研究。

实验室拥有一支高水平的研究团队，包括教授5人、副教授8人、讲师10人，以及在读博士研究生30余人、硕士研究生60余人。实验室近年来承担了多项国家级和省部级科研项目，包括国家重点研发计划、国家自然科学基金重点项目等。

实验室配备了先进的计算设备，包括高性能GPU服务器集群、大数据处理平台等，为科研工作提供了强有力的支撑。""",
                mission="以国家人工智能发展战略为导向，致力于人工智能与机器学习领域的基础研究和应用技术研发，培养高水平的人工智能专业人才，为推动人工智能技术的发展和应用做出贡献。",
                vision="建设成为国际知名、国内领先的人工智能研究机构，在深度学习、计算机视觉、自然语言处理等方向取得具有国际影响力的研究成果，培养一批具有创新精神和实践能力的人工智能人才。",
                history="""2010年：实验室正式成立，初期研究方向聚焦于机器学习和数据挖掘
2013年：获批为省部级重点实验室
2015年：开始深度学习方向的研究，建立第一台GPU服务器集群
2018年：研究成果在顶级会议发表，获得多项重要奖项
2020年：实验室扩建，科研团队和设备规模进一步扩大
2023年：获批国家级重点实验室培育基地""",
                facilities="""高性能计算服务器：
- 10台GPU服务器（NVIDIA A100 80GB × 8 / 服务器）
- 5台GPU服务器（NVIDIA V100 32GB × 8 / 服务器）
- CPU计算节点：20台，总核心数超过1000核

存储系统：
- 分布式存储系统，总容量超过500TB
- 高速缓存存储，支持大模型训练

网络设施：
- 100Gbps高速内网
- 专用科研网络出口

软件平台：
- TensorFlow、PyTorch、MindSpore等深度学习框架
- 自研模型训练和部署平台
- 数据集管理系统""",
                achievements_overview="实验室近年来取得了丰硕的研究成果，在NeurIPS、ICML、CVPR、ICCV、ACL、EMNLP等人工智能领域顶级会议发表论文100余篇，获得国家技术发明奖2项、省部级科技进步奖5项。授权发明专利50余项，软件著作权30余项。",
                is_active=True,
                sort_order=1
            )
            db.add(lab_profile)
            db.commit()
            db.refresh(lab_profile)
            print("✓ 实验室简介已创建")
        
        teachers_data = [
            {
                "name": "张明",
                "name_en": "Ming Zhang",
                "title": "教授",
                "position": "实验室主任、博士生导师",
                "email": "zhangming@university.edu.cn",
                "phone": "010-88888801",
                "office": "科研楼A座401室",
                "research_interests": "深度学习、计算机视觉、模式识别",
                "education": """博士：清华大学 计算机科学与技术 2005-2009
硕士：北京大学 计算机应用技术 2002-2005
学士：浙江大学 计算机科学与技术 1998-2002""",
                "experience": """2020-至今：计算机科学与技术学院 教授、博士生导师
2015-2020：计算机科学与技术学院 副教授、硕士生导师
2012-2015：斯坦福大学 访问学者
2009-2012：计算机科学与技术学院 讲师""",
                "publications": """1. Zhang, M., et al. "Deep Learning for Visual Recognition." NeurIPS 2022.
2. Zhang, M., et al. "Efficient Transformer Architecture for Image Classification." CVPR 2021.
3. Zhang, M., et al. "Attention Mechanisms in Computer Vision: A Survey." IJCV 2020.""",
                "projects": """1. 国家重点研发计划：面向复杂场景的视觉理解与推理（2022-2025）
2. 国家自然科学基金重点项目：深度学习理论与方法研究（2020-2024）
3. 科技部创新2030项目：新一代人工智能关键技术研究（2018-2022）""",
                "honors": """1. 国家技术发明奖二等奖（2021）
2. 教育部自然科学奖一等奖（2020）
3. 国家优秀青年科学基金获得者（2016）
4. 教育部新世纪优秀人才支持计划（2014）""",
                "personal_website": "https://ailab.university.edu.cn/zhangming",
                "lab_profile_id": lab_profile.id,
                "sort_order": 1
            },
            {
                "name": "李华",
                "name_en": "Hua Li",
                "title": "教授",
                "position": "博士生导师",
                "email": "lihua@university.edu.cn",
                "phone": "010-88888802",
                "office": "科研楼A座402室",
                "research_interests": "自然语言处理、大语言模型、知识图谱",
                "education": """博士：中国科学院计算技术研究所 2006-2010
硕士：中国科学技术大学 2003-2006
学士：华中科技大学 1999-2003""",
                "experience": """2018-至今：计算机科学与技术学院 教授、博士生导师
2013-2018：计算机科学与技术学院 副教授
2010-2013：微软亚洲研究院 副研究员""",
                "publications": """1. Li, H., et al. "Large Language Models: A Comprehensive Survey." ACL 2023.
2. Li, H., et al. "Knowledge-Enhanced Pre-training for NLP." EMNLP 2022.
3. Li, H., et al. "Efficient Fine-tuning Strategies for LLMs." NeurIPS 2021.""",
                "projects": """1. 国家自然科学基金面上项目：知识图谱驱动的自然语言理解（2021-2024）
2. 科技部重点项目：大语言模型关键技术研究（2022-2025）""",
                "honors": """1. 教育部科技进步奖一等奖（2022）
2. 中国中文信息学会科学技术奖一等奖（2021）
3. 国家优秀青年科学基金获得者（2017）""",
                "personal_website": "https://ailab.university.edu.cn/lihua",
                "lab_profile_id": lab_profile.id,
                "sort_order": 2
            },
            {
                "name": "王强",
                "name_en": "Qiang Wang",
                "title": "副教授",
                "position": "硕士生导师",
                "email": "wangqiang@university.edu.cn",
                "phone": "010-88888803",
                "office": "科研楼A座403室",
                "research_interests": "强化学习、多智能体系统、机器人学",
                "education": """博士：香港科技大学 电子与计算机工程 2011-2015
硕士：上海交通大学 自动化系 2008-2011
学士：西安交通大学 自动化 2004-2008""",
                "experience": """2019-至今：计算机科学与技术学院 副教授、硕士生导师
2015-2019：计算机科学与技术学院 讲师""",
                "publications": """1. Wang, Q., et al. "Multi-Agent Reinforcement Learning: A Survey." JMLR 2022.
2. Wang, Q., et al. "Efficient Exploration in Reinforcement Learning." ICML 2021.""",
                "projects": """1. 国家自然科学基金青年项目：多智能体强化学习理论与方法（2020-2022）
2. 北京市自然科学基金：面向智能机器人的强化学习研究（2021-2023）""",
                "honors": """1. 中国自动化学会优秀博士论文奖（2016）
2. 香江学者奖（2015）""",
                "personal_website": "https://ailab.university.edu.cn/wangqiang",
                "lab_profile_id": lab_profile.id,
                "sort_order": 3
            }
        ]
        
        for td in teachers_data:
            teacher = db.query(Teacher).filter(Teacher.name == td["name"]).first()
            if not teacher:
                db.add(Teacher(**td))
        db.commit()
        print("✓ 教师信息已创建")
        
        directions_data = [
            {
                "name": "深度学习与计算机视觉",
                "name_en": "Deep Learning and Computer Vision",
                "description": "研究深度学习理论、卷积神经网络、视觉识别、目标检测、图像分割等方向。聚焦于视觉基础模型、视觉语言预训练、多模态学习等前沿课题。",
                "icon": "Picture",
                "key_technologies": "深度学习,卷积神经网络,Transformer,视觉基础模型,目标检测,图像分割,多模态学习",
                "applications": "自动驾驶,医疗影像分析,智能监控,人脸识别,工业质检,遥感图像分析",
                "lab_profile_id": lab_profile.id,
                "sort_order": 1
            },
            {
                "name": "自然语言处理与大语言模型",
                "name_en": "Natural Language Processing and Large Language Models",
                "description": "研究自然语言理解、机器翻译、文本生成、对话系统、知识图谱等方向。重点关注大语言模型（LLM）的理论基础、高效训练、对齐与安全等问题。",
                "icon": "Document",
                "key_technologies": "Transformer,BERT,GPT,大语言模型,预训练,指令微调,RLHF,知识图谱",
                "applications": "智能客服,机器翻译,文本摘要,智能写作,代码生成,智能助手",
                "lab_profile_id": lab_profile.id,
                "sort_order": 2
            },
            {
                "name": "强化学习与智能决策",
                "name_en": "Reinforcement Learning and Intelligent Decision Making",
                "description": "研究强化学习理论、多智能体系统、规划与决策等方向。探索在复杂环境下的自主学习与决策能力，应用于机器人、游戏、推荐系统等场景。",
                "icon": "MagicStick",
                "key_technologies": "深度强化学习,多智能体系统,马尔可夫决策过程,策略梯度,演员-评论家方法,模仿学习",
                "applications": "机器人控制,游戏AI,推荐系统,自动驾驶决策,智能调度",
                "lab_profile_id": lab_profile.id,
                "sort_order": 3
            },
            {
                "name": "机器学习与数据挖掘",
                "name_en": "Machine Learning and Data Mining",
                "description": "研究传统机器学习方法、特征工程、模型可解释性、因果推断等方向。专注于开发高效、可靠的机器学习算法，解决实际应用中的数据建模问题。",
                "icon": "DataLine",
                "key_technologies": "监督学习,无监督学习,半监督学习,集成学习,特征选择,可解释性AI,因果推断",
                "applications": "金融风控,用户画像,异常检测,预测分析,推荐系统",
                "lab_profile_id": lab_profile.id,
                "sort_order": 4
            }
        ]
        
        for dd in directions_data:
            direction = db.query(ResearchDirection).filter(ResearchDirection.name == dd["name"]).first()
            if not direction:
                db.add(ResearchDirection(**dd))
        db.commit()
        print("✓ 研究方向已创建")
        
        achievements_data = [
            {
                "title": "Efficient Vision Transformers with Hierarchical Token Reduction",
                "type": "paper",
                "authors": "张明, 王小明, 李华",
                "publication": "NeurIPS 2023",
                "publication_date": date(2023, 12, 10),
                "journal": "Advances in Neural Information Processing Systems",
                "volume": "36",
                "pages": "12345-12358",
                "abstract": "视觉Transformer在图像识别任务中取得了显著成效，但其在处理高分辨率图像时的计算复杂度限制了其在实际应用中的部署。本文提出了一种层次化的Token约简机制，通过动态选择重要的Token来降低计算开销，同时保持模型性能。实验结果表明，本文方法在ImageNet基准上取得了与现有方法相当的精度，但计算复杂度降低了40%以上。",
                "keywords": "Vision Transformer,Token Reduction,Efficient Inference,Image Classification",
                "doi": "10.48550/arXiv.2311.xxxx",
                "lab_profile_id": lab_profile.id,
                "sort_order": 1
            },
            {
                "title": "Knowledge-Enhanced Pre-training for Domain-Specific NLP",
                "type": "paper",
                "authors": "李华, 张伟, 刘芳",
                "publication": "ACL 2023",
                "publication_date": date(2023, 7, 9),
                "journal": "Annual Meeting of the Association for Computational Linguistics",
                "pages": "5678-5692",
                "abstract": "领域特定的自然语言处理任务通常面临数据稀缺的问题。本文提出了一种知识增强的预训练框架，通过将领域知识图谱融入预训练过程，显著提升了模型在下游任务中的表现。在医疗、法律等多个领域的实验结果表明，本文方法相比传统预训练方法在少样本和零样本场景下取得了显著提升。",
                "keywords": "Knowledge Graph,Pre-training,Domain Adaptation,Few-shot Learning",
                "doi": "10.48550/arXiv.2305.xxxx",
                "lab_profile_id": lab_profile.id,
                "sort_order": 2
            },
            {
                "title": "Multi-Agent Coordination with Communication-Aware Reinforcement Learning",
                "type": "paper",
                "authors": "王强, 赵阳, 陈晨",
                "publication": "ICML 2023",
                "publication_date": date(2023, 7, 23),
                "journal": "International Conference on Machine Learning",
                "pages": "34567-34580",
                "abstract": "多智能体协同是人工智能领域的核心问题之一。本文提出了一种通信感知的强化学习方法，通过学习智能体间的有效通信策略来提升协同性能。与传统方法不同，本文的框架能够自适应地决定何时通信以及通信什么内容。在多个多智能体基准环境中的实验验证了本文方法的有效性。",
                "keywords": "Multi-Agent Reinforcement Learning,Communication,Coordination",
                "doi": "10.48550/arXiv.2306.xxxx",
                "lab_profile_id": lab_profile.id,
                "sort_order": 3
            },
            {
                "title": "一种用于图像识别的轻量化Transformer网络架构",
                "type": "patent",
                "authors": "张明, 王小明",
                "patent_number": "CN202310234567.8",
                "publication_date": date(2023, 3, 15),
                "abstract": "本发明公开了一种用于图像识别的轻量化Transformer网络架构，属于计算机视觉技术领域。所述架构包括：特征提取模块、层次化注意力模块、特征聚合模块。本发明通过设计高效的注意力机制和特征约简策略，在保持识别精度的同时大幅降低了模型参数量和计算开销，特别适合部署在移动端和边缘设备上。",
                "keywords": "Transformer,轻量化网络,图像识别,边缘部署",
                "lab_profile_id": lab_profile.id,
                "sort_order": 4
            },
            {
                "title": "面向复杂场景的视觉理解与推理",
                "type": "project",
                "authors": "张明, 李华, 王强",
                "project_number": "2022YFBXXXXX",
                "funding_amount": 800.0,
                "funding_source": "国家重点研发计划",
                "publication_date": date(2022, 10, 1),
                "abstract": "本项目针对复杂场景下的视觉理解与推理问题，研究视觉基础模型、多模态学习、因果推理等核心技术。目标是构建能够理解复杂场景、进行逻辑推理的人工智能系统，应用于自动驾驶、智能机器人等领域。",
                "keywords": "视觉理解,多模态学习,因果推理,视觉基础模型",
                "lab_profile_id": lab_profile.id,
                "sort_order": 5
            },
            {
                "title": "基于知识图谱的智能问答系统",
                "type": "software",
                "authors": "李华, 张伟",
                "publication_date": date(2023, 6, 1),
                "abstract": "本软件是一套基于知识图谱的智能问答系统，支持自然语言问题理解、知识图谱检索、答案生成等功能。系统采用大语言模型结合知识图谱检索增强的技术路线，能够准确回答领域知识问题。",
                "keywords": "知识图谱,智能问答,大语言模型,检索增强",
                "lab_profile_id": lab_profile.id,
                "sort_order": 6
            }
        ]
        
        for ad in achievements_data:
            achievement = db.query(ResearchAchievement).filter(
                ResearchAchievement.title == ad["title"]
            ).first()
            if not achievement:
                db.add(ResearchAchievement(**ad))
        db.commit()
        print("✓ 研究成果已创建")
        
        members_data = [
            {
                "name": "陈博文",
                "student_id": "B2023001",
                "degree": "博士",
                "grade": "2023级",
                "major": "计算机科学与技术",
                "advisor": "张明教授",
                "research_topic": "视觉Transformer高效推理研究",
                "email": "chenbw@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2023, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 1
            },
            {
                "name": "刘思远",
                "student_id": "B2022002",
                "degree": "博士",
                "grade": "2022级",
                "major": "计算机应用技术",
                "advisor": "李华教授",
                "research_topic": "大语言模型高效微调",
                "email": "liusy@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2022, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 2
            },
            {
                "name": "张伟豪",
                "student_id": "M2023001",
                "degree": "硕士",
                "grade": "2023级",
                "major": "计算机科学与技术",
                "advisor": "王强副教授",
                "research_topic": "多智能体强化学习",
                "email": "zhangwh@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2023, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 3
            },
            {
                "name": "李雨晴",
                "student_id": "M2023002",
                "degree": "硕士",
                "grade": "2023级",
                "major": "软件工程",
                "advisor": "张明教授",
                "research_topic": "目标检测与追踪",
                "email": "liyq@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2023, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 4
            },
            {
                "name": "王子轩",
                "student_id": "M2022001",
                "degree": "硕士",
                "grade": "2022级",
                "major": "计算机科学与技术",
                "advisor": "李华教授",
                "research_topic": "知识图谱构建",
                "email": "wangzx@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2022, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 5
            },
            {
                "name": "陈晓宇",
                "student_id": "B2021001",
                "degree": "博士",
                "grade": "2021级",
                "major": "计算机科学与技术",
                "advisor": "张明教授",
                "research_topic": "医学影像智能分析",
                "email": "chenxy@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2021, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 6
            },
            {
                "name": "赵晓彤",
                "student_id": "M2022002",
                "degree": "硕士",
                "grade": "2022级",
                "major": "人工智能",
                "advisor": "王强副教授",
                "research_topic": "强化学习在游戏AI中的应用",
                "email": "zhaox@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2022, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 7
            },
            {
                "name": "孙浩然",
                "student_id": "B2022003",
                "degree": "博士",
                "grade": "2022级",
                "major": "计算机应用技术",
                "advisor": "李华教授",
                "research_topic": "文本生成与评估",
                "email": "sunhr@university.edu.cn",
                "status": "active",
                "enrollment_date": date(2022, 9, 1),
                "lab_profile_id": lab_profile.id,
                "sort_order": 8
            }
        ]
        
        for md in members_data:
            member = db.query(LabMember).filter(LabMember.student_id == md["student_id"]).first()
            if not member:
                db.add(LabMember(**md))
        db.commit()
        print("✓ 实验室成员已创建")
        
        activities_data = [
            {
                "title": "2024年春季团建活动",
                "description": "实验室全体成员参加了春季团建活动，包括户外拓展训练、团队协作游戏、烧烤聚餐等环节。通过这次活动，大家增进了相互了解，提升了团队凝聚力。",
                "activity_date": date(2024, 4, 15),
                "location": "北京近郊团建基地",
                "participants": "实验室全体教师和学生",
                "image_urls": "",
                "lab_profile_id": lab_profile.id,
                "sort_order": 1
            },
            {
                "title": "2023年年终总结会",
                "description": "实验室举行2023年年终总结会，各位老师和学生代表汇报了年度工作进展和科研成果。会议还表彰了年度优秀学生，并对2024年的研究工作进行了规划。",
                "activity_date": date(2024, 1, 12),
                "location": "科研楼会议室",
                "participants": "实验室全体成员",
                "image_urls": "",
                "lab_profile_id": lab_profile.id,
                "sort_order": 2
            },
            {
                "title": "学术交流研讨会",
                "description": "实验室邀请了清华大学、北京大学等知名高校的专家学者进行学术交流，分享最新研究成果。会议期间，实验室研究生也汇报了各自的研究进展。",
                "activity_date": date(2023, 11, 20),
                "location": "计算机学院学术报告厅",
                "participants": "实验室成员及特邀嘉宾",
                "image_urls": "",
                "lab_profile_id": lab_profile.id,
                "sort_order": 3
            },
            {
                "title": "2023年新生见面会",
                "description": "为欢迎2023级新生加入实验室，举行了新生见面会。各位导师介绍了各自的研究方向，高年级学长分享了科研经验，帮助新生快速适应实验室生活。",
                "activity_date": date(2023, 9, 10),
                "location": "科研楼A座401",
                "participants": "实验室师生",
                "image_urls": "",
                "lab_profile_id": lab_profile.id,
                "sort_order": 4
            }
        ]
        
        for ad in activities_data:
            activity = db.query(TeamActivity).filter(TeamActivity.title == ad["title"]).first()
            if not activity:
                db.add(TeamActivity(**ad))
        db.commit()
        print("✓ 团建活动已创建")
        
        servers_data = [
            {
                "name": "GPU服务器01-A100",
                "code": "GPU001",
                "hostname": "gpu001.ailab.local",
                "ip_address": "192.168.1.101",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房A区",
                "rack": "A01",
                "model": "NVIDIA DGX A100",
                "brand": "NVIDIA",
                "status": "available",
                "is_monitored": True
            },
            {
                "name": "GPU服务器02-A100",
                "code": "GPU002",
                "hostname": "gpu002.ailab.local",
                "ip_address": "192.168.1.102",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房A区",
                "rack": "A01",
                "model": "NVIDIA DGX A100",
                "brand": "NVIDIA",
                "status": "available",
                "is_monitored": True
            },
            {
                "name": "GPU服务器03-V100",
                "code": "GPU003",
                "hostname": "gpu003.ailab.local",
                "ip_address": "192.168.1.103",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房A区",
                "rack": "A02",
                "model": "NVIDIA DGX V100",
                "brand": "NVIDIA",
                "status": "available",
                "is_monitored": True
            },
            {
                "name": "GPU服务器04-V100",
                "code": "GPU004",
                "hostname": "gpu004.ailab.local",
                "ip_address": "192.168.1.104",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房A区",
                "rack": "A02",
                "model": "NVIDIA DGX V100",
                "brand": "NVIDIA",
                "status": "maintenance",
                "is_monitored": True
            },
            {
                "name": "CPU计算节点01",
                "code": "CPU001",
                "hostname": "cpu001.ailab.local",
                "ip_address": "192.168.1.111",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房B区",
                "rack": "B01",
                "model": "Dell PowerEdge R750",
                "brand": "Dell",
                "status": "available",
                "is_monitored": True
            },
            {
                "name": "存储服务器01",
                "code": "STOR001",
                "hostname": "stor001.ailab.local",
                "ip_address": "192.168.1.201",
                "ssh_port": 22,
                "ssh_user": "admin",
                "location": "科研楼机房B区",
                "rack": "B02",
                "model": "Dell PowerStore 5200",
                "brand": "Dell",
                "status": "available",
                "is_monitored": True
            }
        ]
        
        for sd in servers_data:
            server = db.query(Server).filter(Server.code == sd["code"]).first()
            if not server:
                server = Server(**sd)
                db.add(server)
                db.commit()
                db.refresh(server)
                
                if sd["code"].startswith("GPU"):
                    resource = ServerResource(
                        server_id=server.id,
                        total_cpu_cores=128,
                        used_cpu_cores=0,
                        total_cpu_sockets=2,
                        cpu_model="Intel Xeon Gold 6348",
                        cpu_frequency="2.6GHz",
                        total_memory_gb=512.0,
                        used_memory_gb=0.0,
                        total_storage_tb=10.0,
                        used_storage_tb=2.5,
                        storage_type="NVMe SSD",
                        total_gpus=8 if "A100" in sd["model"] else 4,
                        used_gpus=0,
                        gpu_model="NVIDIA A100 80GB" if "A100" in sd["model"] else "NVIDIA V100 32GB",
                        gpu_memory_gb=80.0 if "A100" in sd["model"] else 32.0,
                        network_bandwidth_gbps=100.0,
                        cpu_usage_percent=15.5,
                        memory_usage_percent=22.3,
                        gpu_usage_percent=0.0,
                        disk_usage_percent=25.0,
                        uptime_seconds=864000
                    )
                elif sd["code"].startswith("CPU"):
                    resource = ServerResource(
                        server_id=server.id,
                        total_cpu_cores=64,
                        used_cpu_cores=0,
                        total_cpu_sockets=2,
                        cpu_model="Intel Xeon Gold 6338",
                        cpu_frequency="2.0GHz",
                        total_memory_gb=256.0,
                        used_memory_gb=0.0,
                        total_storage_tb=4.0,
                        used_storage_tb=1.0,
                        storage_type="SAS SSD",
                        total_gpus=0,
                        used_gpus=0,
                        network_bandwidth_gbps=25.0,
                        cpu_usage_percent=35.2,
                        memory_usage_percent=45.8,
                        gpu_usage_percent=0.0,
                        disk_usage_percent=25.0,
                        uptime_seconds=1728000
                    )
                else:
                    resource = ServerResource(
                        server_id=server.id,
                        total_cpu_cores=32,
                        used_cpu_cores=0,
                        total_cpu_sockets=2,
                        cpu_model="Intel Xeon Silver 4314",
                        cpu_frequency="2.4GHz",
                        total_memory_gb=128.0,
                        used_memory_gb=0.0,
                        total_storage_tb=500.0,
                        used_storage_tb=150.0,
                        storage_type="HDD RAID",
                        total_gpus=0,
                        used_gpus=0,
                        network_bandwidth_gbps=100.0,
                        cpu_usage_percent=5.5,
                        memory_usage_percent=12.3,
                        gpu_usage_percent=0.0,
                        disk_usage_percent=30.0,
                        uptime_seconds=2592000
                    )
                db.add(resource)
                db.commit()
        print("✓ 服务器信息已创建")
        
        print("\n✅ 示例数据初始化完成！")
        print("""
可使用以下账号登录：
- 管理员：admin / admin123
- 教师：teacher / teacher123
- 学生：student / student123
        """)
        
    except Exception as e:
        print(f"❌ 初始化数据失败：{e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_sample_data()
