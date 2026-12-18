package com.campus.evaluation.service;

import com.campus.evaluation.common.BizException;
import com.campus.evaluation.vo.FileInfoVO;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;

@Service
public class FileStorageService {

    private static final Set<String> ALLOWED_EXTENSIONS = Set.of("jpg", "jpeg", "png", "gif", "webp", "pdf");
    private static final long MAX_SIZE = 10L * 1024 * 1024;

    private final Path uploadDirectory;

    public FileStorageService(@Value("${app.upload-dir:./uploads}") String uploadDir) {
        this.uploadDirectory = Paths.get(uploadDir).toAbsolutePath().normalize();
        try {
            Files.createDirectories(this.uploadDirectory);
        } catch (IOException ex) {
            throw new IllegalStateException("Cannot create upload directory: " + this.uploadDirectory, ex);
        }
    }

    public FileInfoVO store(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BizException(400, "A file is required");
        }
        if (file.getSize() > MAX_SIZE) {
            throw new BizException(400, "File is too large (maximum 10 MB)");
        }
        String originalName = file.getOriginalFilename() == null ? "file" : file.getOriginalFilename();
        String extension = extensionOf(originalName);
        if (!ALLOWED_EXTENSIONS.contains(extension)) {
            throw new BizException(400, "Only image files (jpg, jpeg, png, gif, webp) and PDF files are allowed");
        }
        String storedName = UUID.randomUUID().toString().replace("-", "") + "." + extension;
        Path target = uploadDirectory.resolve(storedName).normalize();
        if (!target.startsWith(uploadDirectory)) {
            throw new BizException(400, "Invalid file name");
        }
        try {
            file.transferTo(target);
        } catch (IOException ex) {
            throw new BizException(500, "Failed to store the uploaded file");
        }
        String type = file.getContentType();
        if (type == null || type.isBlank()) {
            type = "pdf".equals(extension) ? "application/pdf" : "image/" + ("jpg".equals(extension) ? "jpeg" : extension);
        }
        return new FileInfoVO("/uploads/" + storedName, originalName, file.getSize(), type);
    }

    /**
     * Validate that an attachment reference passed back by a client is one of
     * the files stored by this application, not an arbitrary external URL.
     */
    public void validateStoredUrl(String url, String label) {
        if (url == null || url.isBlank()) {
            return;
        }
        if (!url.startsWith("/uploads/") || url.contains("..")) {
            throw new BizException(400, label + " must be an uploaded file");
        }
        String storedName = url.substring("/uploads/".length());
        Path file = uploadDirectory.resolve(storedName).normalize();
        if (!file.startsWith(uploadDirectory) || !Files.isRegularFile(file)) {
            throw new BizException(400, label + " was not found on the server");
        }
    }

    private String extensionOf(String filename) {
        int index = filename.lastIndexOf('.');
        if (index < 0 || index == filename.length() - 1) {
            return "";
        }
        return filename.substring(index + 1).toLowerCase(Locale.ROOT);
    }
}
