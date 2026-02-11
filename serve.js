// 安装依赖：npm install express mongoose cors
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const app = express();

// 连接数据库（需要先安装MongoDB或使用MongoDB Atlas云服务）
mongoose.connect('mongodb+srv://myuser:1234567890@volice1.wxgkvtc.mongodb.net/?retryWrites=true&w=majority&appName=volice1', {
  useNewUrlParser: true,
  useUnifiedTopology: true
})
.then(() => console.log('数据库连接成功'))
.catch(err => console.error('数据库连接失败:', err));

// 定义留言数据模型
const noteSchema = new mongoose.Schema({
  name: String,
  content: String,
  display: Boolean, // 是否公开
  timestamp: String
});
const Note = mongoose.model('Note', noteSchema);

// 中间件
app.use(cors()); // 允许跨域访问
app.use(express.json()); // 解析JSON请求

// API接口：获取所有公开留言
app.get('/notes', async (req, res) => {
  try {
    const notes = await Note.find({ display: true })
      .sort({ timestamp: -1 }) // 按时间倒序
      .limit(100); // 限制最多100条
    res.json(notes);
  } catch (err) {
    res.status(500).json({ error: '获取留言失败' });
  }
});

// API接口：提交新留言
app.post('/notes', async (req, res) => {
  try {
    const newNote = new Note(req.body);
    await newNote.save();
    res.status(201).json({ message: '留言保存成功' });
  } catch (err) {
    res.status(500).json({ error: '保存留言失败' });
  }
});

// 启动服务器
const port = process.env.PORT || 3000;
app.listen(port, () => {
  console.log(`服务器运行在 http://localhost:${port}`);
});
    